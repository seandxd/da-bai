#!/usr/bin/env python3
"""
白泽素材源适配器调度器 v1

用法:
    python3 adapter.py list                # 列出所有适配器
    python3 adapter.py collect <id>        # 运行单个适配器
    python3 adapter.py collect all         # 运行所有适配器
    python3 adapter.py test <id>           # 测试单个适配器（smoke test）
    python3 adapter.py test all            # 测试所有适配器

输出:
    collect: 统一 ArticleItem JSON 格式
    test:    适配器状态 + 错误信息
"""

import asyncio
import hashlib
import importlib.util
import json
import os
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# === Constants ===
ADAPTER_DIR = Path(__file__).parent
ADAPTER_REGISTRY = ADAPTER_DIR / 'adapters.json'
OUTPUT_DIR = ADAPTER_DIR.parent.parent / 'output' / 'source-adapter'  # 输出到 skill 的 output 目录
SKILL_DIR = ADAPTER_DIR.parent.parent  # content-automation-pipeline/
MATERIAL_POOL = SKILL_DIR.parent.parent.parent / 'baize-kb' / 'wiki' / '公众号' / '素材池.md'
# 如果素材池路径不确定，退到本地
if not MATERIAL_POOL.exists():
    MATERIAL_POOL = OUTPUT_DIR / 'material-pool.md'

# === Data Models ===

@dataclass
class ArticleItem:
    """采集结果条目——统一输出格式"""
    title: str
    url: str
    summary: str
    source_id: str
    source_name: str
    publish_date: Optional[str] = None
    content_type: str = 'article'
    tags: list = field(default_factory=list)
    collected_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self):
        return asdict(self)

    def fingerprint(self) -> str:
        """内容指纹，用于去重"""
        raw = f"{self.title}|{self.url}".encode('utf-8')
        return hashlib.md5(raw).hexdigest()


@dataclass
class CollectorResult:
    """采集结果"""
    adapter_id: str
    adapter_name: str
    success: bool
    items: list = field(default_factory=list)
    error: Optional[str] = None
    duration_ms: float = 0.0
    skipped: int = 0  # 去重跳过的数量


# === Collector Context ===

class HttpHelper:
    """HTTP 采集工具"""
    
    @staticmethod
    async def get(url: str, headers: dict = None) -> Optional[str]:
        """发起 GET 请求，返回文本内容"""
        import urllib.request
        default_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        if headers:
            default_headers.update(headers)
        try:
            req = urllib.request.Request(url, headers=default_headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.read().decode('utf-8', errors='replace')
        except Exception as e:
            return None

    @staticmethod
    async def get_json(url: str, headers: dict = None) -> Optional[dict]:
        """发起 GET 请求，返回 JSON"""
        text = await HttpHelper.get(url, headers)
        if text:
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return None
        return None


class CollectorContext:
    """采集上下文"""
    
    def __init__(self, adapter_id: str, limit: int = 10, config: dict = None):
        self.adapter_id = adapter_id
        self.limit = limit
        self.config = config or {}
        self.http = HttpHelper()
        self._logs = []
    
    async def log(self, level: str, msg: str):
        entry = f"[{level}] [{self.adapter_id}] {msg}"
        self._logs.append(entry)
        print(entry, file=sys.stderr)


# === Adapter Discovery ===

def discover_adapters() -> dict:
    """发现所有适配器文件"""
    adapters = {}
    for f in sorted(ADAPTER_DIR.glob('*.py')):
        if f.name in ('adapter.py', '__init__.py', 'adapters.py'):
            continue
        try:
            spec = importlib.util.spec_from_file_location(f.stem, f)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            
            # 检查必备接口
            adapter_id = getattr(mod, 'ADAPTER_ID', f.stem)
            adapter_name = getattr(mod, 'ADAPTER_NAME', f.stem)
            
            if not hasattr(mod, 'collect'):
                print(f"  ⚠️  {f.name}: 缺少 collect() 函数，跳过", file=sys.stderr)
                continue
            
            adapters[adapter_id] = {
                'module': mod,
                'name': adapter_name,
                'file': f.name,
                'platform': getattr(mod, 'ADAPTER_PLATFORM', 'unknown'),
                'strategy': getattr(mod, 'ADAPTER_STRATEGY', 'manual'),
                'schedule': getattr(mod, 'ADAPTER_SCHEDULE', 'ondemand'),
                'description': getattr(mod, 'ADAPTER_DESCRIPTION', ''),
            }
        except Exception as e:
            print(f"  ❌  {f.name}: 加载失败 - {e}", file=sys.stderr)
    
    return adapters


# === Dedup ===

class DedupTracker:
    """去重追踪器——基于内存指纹集合"""
    
    def __init__(self):
        self._seen = set()
    
    def is_duplicate(self, item: ArticleItem) -> bool:
        fp = item.fingerprint()
        if fp in self._seen:
            return True
        self._seen.add(fp)
        return False


# === Collection Engine ===

async def collect_one(adapter_id: str, limit: int = 10, dedup: DedupTracker = None) -> CollectorResult:
    """运行单个适配器采集"""
    adapters = discover_adapters()
    
    if adapter_id not in adapters:
        return CollectorResult(
            adapter_id=adapter_id,
            adapter_name=adapter_id,
            success=False,
            error=f"适配器 '{adapter_id}' 未找到"
        )
    
    info = adapters[adapter_id]
    mod = info['module']
    
    ctx = CollectorContext(adapter_id, limit, getattr(mod, 'ADAPTER_CONFIG', {}))
    result = CollectorResult(adapter_id=adapter_id, adapter_name=info['name'], success=False)
    
    start = time.time()
    try:
        items = await mod.collect(ctx)
        result.duration_ms = (time.time() - start) * 1000
        
        if not items:
            result.success = True
            result.items = []
            return result
        
        # 验证输出格式
        valid_items = []
        for item in items:
            if isinstance(item, dict):
                item = ArticleItem(**item)
            if not isinstance(item, ArticleItem):
                continue
            if not item.title or not item.url:
                continue
            # 填充元数据
            if not item.source_id:
                item.source_id = adapter_id
            if not item.source_name:
                item.source_name = info['name']
            
            # 去重
            if dedup and dedup.is_duplicate(item):
                result.skipped += 1
                continue
            
            valid_items.append(item)
        
        result.items = valid_items
        result.success = True
        
    except Exception as e:
        result.success = False
        result.error = f"{type(e).__name__}: {str(e)}"
        result.duration_ms = (time.time() - start) * 1000
    
    return result


async def collect_all(limit: int = 10) -> list[CollectorResult]:
    """运行所有适配器"""
    adapters = discover_adapters()
    dedup = DedupTracker()
    results = []
    
    for adapter_id in sorted(adapters.keys()):
        result = await collect_one(adapter_id, limit, dedup)
        results.append(result)
    
    return results


# === Test ===

async def test_one(adapter_id: str) -> dict:
    """测试单个适配器"""
    result = await collect_one(adapter_id, limit=3)
    return {
        'adapter_id': result.adapter_id,
        'adapter_name': result.adapter_name,
        'success': result.success,
        'items_count': len(result.items),
        'skipped': result.skipped,
        'error': result.error,
        'duration_ms': round(result.duration_ms, 1),
        'sample_items': [
            {'title': i.title, 'url': i.url, 'summary': i.summary[:80] + '...' if len(i.summary) > 80 else i.summary}
            for i in result.items[:2]
        ],
    }


async def test_all() -> list[dict]:
    """测试所有适配器"""
    adapters = discover_adapters()
    results = []
    for adapter_id in sorted(adapters.keys()):
        r = await test_one(adapter_id)
        results.append(r)
    return results


# === Output Helpers ===

def write_material_pool(results: list[CollectorResult]):
    """将采集结果写入素材池"""
    from datetime import date
    today = date.today().isoformat()
    
    # 收集所有条目
    all_items = []
    for r in results:
        if r.success and r.items:
            all_items.extend(r.items)
    
    if not all_items:
        return
    
    # 追加到素材池文件
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    pool_file = MATERIAL_POOL
    pool_file.parent.mkdir(parents=True, exist_ok=True)
    
    # 构建追加内容
    lines = []
    lines.append(f"\n## 采集报告 {today}\n")
    
    for item in all_items:
        tags_str = ' '.join(f'#{t}' for t in item.tags) if item.tags else ''
        date_str = f" ({item.publish_date})" if item.publish_date else ""
        summary_short = item.summary[:100] + '...' if len(item.summary) > 100 else item.summary
        
        lines.append(f"- [{item.source_name}] **{item.title}**{date_str}")
        lines.append(f"  {summary_short}")
        lines.append(f"  [{item.url}]({item.url}) {tags_str}")
        lines.append("")
    
    content = '\n'.join(lines)
    
    # 追加写入
    with open(pool_file, 'a', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  📝 已追加 {len(all_items)} 条到素材池: {pool_file}", file=sys.stderr)


def print_collect_report(results: list[CollectorResult], mode: str = 'human'):
    """输出采集报告"""
    total_items = sum(len(r.items) for r in results)
    total_skipped = sum(r.skipped for r in results)
    successes = sum(1 for r in results if r.success)
    failures = sum(1 for r in results if not r.success)
    
    if mode == 'json':
        report = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'summary': {
                'total_adapters': len(results),
                'success': successes,
                'failure': failures,
                'items_collected': total_items,
                'items_deduplicated': total_skipped,
            },
            'results': [
                {
                    'adapter_id': r.adapter_id,
                    'adapter_name': r.adapter_name,
                    'success': r.success,
                    'items_count': len(r.items),
                    'skipped': r.skipped,
                    'error': r.error,
                    'duration_ms': round(r.duration_ms, 1),
                }
                for r in results
            ],
            'items': [
                item.to_dict() for r in results if r.success
                for item in r.items
            ]
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    
    # Human readable
    print(f"\n{'='*60}")
    print(f"采集报告 | {successes}/{len(results)} 成功 | {total_items} 条素材 | {total_skipped} 条去重")
    print(f"{'='*60}")
    
    for r in results:
        status = '✅' if r.success else '❌'
        print(f"  {status} {r.adapter_name} ({r.adapter_id})")
        print(f"     {len(r.items)} 条 | {round(r.duration_ms, 0)}ms")
        if r.error:
            print(f"     ⚠️  {r.error}")
        if r.skipped:
            print(f"     ↺ 去重跳过 {r.skipped} 条")
        # 显示前3条标题
        for item in r.items[:3]:
            print(f"     📄 {item.title}")
    
    print(f"{'='*60}\n")


# === CLI ===

def cmd_list():
    """列出所有适配器"""
    adapters = discover_adapters()
    if not adapters:
        print("(无适配器)")
        return
    
    print(f"\n白泽素材源适配器 ({len(adapters)} 个)")
    print(f"{'='*60}")
    
    for aid, info in sorted(adapters.items()):
        icon = {'browser': '🌐', 'http': '📡', 'manual': '📋'}.get(info['strategy'], '❓')
        sched = {'daily': '每日', 'weekly': '每周', 'ondemand': '按需'}.get(info['schedule'], info['schedule'])
        print(f"  {icon} {info['name']} ({aid})")
        print(f"     {info['description']}")
        print(f"     策略: {info['strategy']} | 平台: {info['platform']} | 排期: {sched}")
        print()


def main():
    if len(sys.argv) < 2:
        print("用法: python3 adapter.py <list|collect|test> [id|all]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'list':
        cmd_list()
        return
    
    if command == 'collect':
        target = sys.argv[2] if len(sys.argv) > 2 else 'all'
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        
        if target == 'all':
            results = asyncio.run(collect_all(limit))
        else:
            result = asyncio.run(collect_one(target, limit))
            results = [result]
        
        # 输出报告
        print_collect_report(results, mode='human')
        
        # 写入素材池
        write_material_pool(results)
        
        # JSON 输出到 stdout 供管道使用
        success_count = sum(1 for r in results if r.success)
        total_count = sum(len(r.items) for r in results)
        
        # 用于 cronjob 判断
        if len(results) == 1:
            sys.exit(0 if results[0].success else 1)
        else:
            sys.exit(0 if success_count > 0 else 1)
    
    elif command == 'test':
        target = sys.argv[2] if len(sys.argv) > 2 else 'all'
        
        if target == 'all':
            results = asyncio.run(test_all())
        else:
            result = asyncio.run(test_one(target))
            results = [result]
        
        print(json.dumps(results, ensure_ascii=False, indent=2))
    
    else:
        print(f"未知命令: {command}")
        print("用法: python3 adapter.py <list|collect|test> [id|all]")
        sys.exit(1)


if __name__ == '__main__':
    main()
