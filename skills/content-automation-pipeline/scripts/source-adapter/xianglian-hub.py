#!/usr/bin/env python3
"""
乡链Hub 素材源适配器 v2

采集源: 在地文化品牌发现与传播公众号
微信ID: gh_ccccb37771c3
策略:   browser → HTTP fallback
排期:   weekly

采集方式:
  主要: bb-browser site sogou/weixin "乡链Hub" --json
  备选: sogou 微信搜索 HTTP
"""

import asyncio
import json
import subprocess

try:
    from _sogou_utils import parse_sogou_results
except ImportError:
    from source_adapter._sogou_utils import parse_sogou_results

# === Metadata ===

ADAPTER_ID = 'xianglian-hub'
ADAPTER_NAME = '乡链Hub'
ADAPTER_PLATFORM = 'weixin'
ADAPTER_STRATEGY = 'browser'
ADAPTER_SCHEDULE = 'weekly'
ADAPTER_DESCRIPTION = '在地文化品牌发现与传播公众号'
ADAPTER_ICON = '🌐'

SEARCH_KEYWORD = '乡链Hub'
DEFAULT_TAGS = ['在地文化', '品牌案例', '乡链Hub']


def make_item(title: str, url: str, summary: str = '',
              publish_date=None):
    return {
        'title': title, 'url': url, 'summary': (summary or '')[:300],
        'source_id': ADAPTER_ID, 'source_name': ADAPTER_NAME,
        'content_type': 'article', 'tags': DEFAULT_TAGS,
        'publish_date': publish_date,
    }


def _try_bb_browser(limit: int) -> list[dict]:
    """尝试 bb-browser 采集"""
    for cmd in [
        ['npx', 'bb-browser', 'site', 'sogou/weixin', '--query', SEARCH_KEYWORD, '--json'],
        ['node', '/c/Users/seanjob/AppData/Roaming/npm/node_modules/bb-browser/dist/cli.js',
         'site', 'sogou/weixin', '--query', SEARCH_KEYWORD, '--json'],
    ]:
        try:
            out = subprocess.run(
                cmd + [f'count={limit}'],
                capture_output=True, text=True, timeout=30
            )
            if out.returncode == 0 and out.stdout.strip():
                data = json.loads(out.stdout)
                if isinstance(data, list):
                    return [
                        make_item(d.get('title', ''), d.get('url', ''),
                                  d.get('snippet', ''), d.get('time', None))
                        for d in data[:limit]
                    ]
        except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
            continue
    return []


def _try_http(limit: int) -> list[dict]:
    """尝试 sogou HTTP 搜索"""
    try:
        import urllib.request, urllib.parse
        encoded = urllib.parse.quote(SEARCH_KEYWORD, safe='')
        url = f'https://weixin.sogou.com/weixin?query={encoded}&type=2&page=1&ie=utf8'
        req = urllib.request.Request(
            url,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                     'Accept-Language': 'zh-CN,zh;q=0.9'}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode('utf-8', errors='replace')
        
        results = parse_sogou_results(html)
        return [make_item(r['title'], r['url'], r['summary'], r['publish_date'])
                for r in results[:limit]]
    except Exception:
        return []


async def collect(ctx) -> list[dict]:
    """采集乡链Hub最新文章"""
    limit = min(ctx.limit, 20)
    await ctx.log('info', f'开始采集 {ADAPTER_NAME} (limit={limit})')
    
    # 方式1: bb-browser
    items = _try_bb_browser(limit)
    if items:
        await ctx.log('info', f'通过 bb-browser 获取 {len(items)} 条')
        return items
    
    # 方式2: HTTP 搜索
    items = _try_http(limit)
    if items:
        await ctx.log('info', f'通过 HTTP 搜索获取 {len(items)} 条')
        return items
    
    await ctx.log('warn', '自动采集未获取到数据，需手动采集')
    return []


async def diagnose(ctx) -> dict:
    """诊断"""
    import urllib.request
    status = {'adapter_id': ADAPTER_ID, 'name': ADAPTER_NAME}
    try:
        req = urllib.request.Request('https://weixin.sogou.com/',
                                     headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            status['sogou_reachable'] = resp.status == 200
    except Exception as e:
        status['sogou_reachable'] = False
        status['sogou_error'] = str(e)
    return status
