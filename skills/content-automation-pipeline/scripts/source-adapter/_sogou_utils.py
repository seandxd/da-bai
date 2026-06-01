#!/usr/bin/env python3
"""
白泽适配器共享工具模块

提供：
- sogou搜索结果解析（标题/链接/摘要/日期）
- HTML实体解码
- 搜狗时间戳解析
- 搜狗链接转原始链接
"""

import re
import time
from datetime import datetime
from html import unescape as html_unescape


# === HTML 解码 ===

def clean_html(raw: str) -> str:
    """清理HTML标签和实体，包括搜狗高亮标记"""
    if not raw:
        return ''
    # 先去掉搜狗的高亮标记
    text = re.sub(r'<!--red_beg-->|<!--red_end-->', '', raw)
    # 去掉 <em> 标签（搜狗搜索结果高亮）
    text = re.sub(r'</?em[^>]*>', '', text)
    # 解码HTML实体
    text = html_unescape(text)
    # 去掉多余空白
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# === 搜狗时间解析 ===

# sogou的日期格式示例：
#   document.write(timeConvert('1608013835'))  → Unix timestamp
#   2026年05月22日                              → 中文日期
#   4天前                                       → 相对时间
#   05-22                                       → 月-日
#   今天                                         → 今天
#   1小时前                                      → 相对时间

SOGOU_TIMESTAMP_PATTERN = re.compile(r"timeConvert\s*\(\s*'?(\d+)'?\s*\)")
CHINESE_DATE_PATTERN = re.compile(r'(\d{4})年(\d{1,2})月(\d{1,2})日')
SHORT_DATE_PATTERN = re.compile(r'(\d{1,2})-(\d{1,2})')
RELATIVE_PATTERN = re.compile(r'(\d+)\s*(天|小时|分钟|秒)前')
YEAR_PREFIX = str(datetime.now().year)

def parse_sogou_date(raw: str) -> str | None:
    """
    解析搜狗搜索结果中的日期文本，返回 ISO 日期或 None
    
    Examples:
        "document.write(timeConvert('1608013835'))" → "2020-12-15"
        "2026年05月22日" → "2026-05-22"
        "4天前" → "2026-05-18" (相对当前)
        "05-22" → "2026-05-22"
        "今天" → "2026-05-22"
    """
    if not raw:
        return None
    
    text = clean_html(raw)
    now = time.time()
    
    # 1. Unix timestamp from sogou's timeConvert()
    m = SOGOU_TIMESTAMP_PATTERN.search(text)
    if m:
        ts = int(m.group(1))
        # sogou 的 timestamps 可能是秒级
        if ts > 1000000000:  # 肯定是秒级 Unix 时间戳
            dt = datetime.fromtimestamp(ts)
            return dt.strftime('%Y-%m-%d')
        # 也可能是毫秒级
        if ts > 1000000000000:
            dt = datetime.fromtimestamp(ts / 1000)
            return dt.strftime('%Y-%m-%d')
    
    # 2. 中文日期: 2026年05月22日
    m = CHINESE_DATE_PATTERN.search(text)
    if m:
        return f"{m.group(1)}-{m.group(2).zfill(2)}-{m.group(3).zfill(2)}"
    
    # 3. 相对日期: "4天前"
    m = RELATIVE_PATTERN.search(text)
    if m:
        num = int(m.group(1))
        unit = m.group(2)
        seconds = num * {
            '天': 86400, '小时': 3600, '分钟': 60, '秒': 1
        }.get(unit, 0)
        dt = datetime.fromtimestamp(now - seconds)
        return dt.strftime('%Y-%m-%d')
    
    # 4. 短日期: "05-22"
    m = SHORT_DATE_PATTERN.search(text)
    if m:
        return f"{YEAR_PREFIX}-{m.group(1).zfill(2)}-{m.group(2).zfill(2)}"
    
    # 5. "今天"
    if '今天' in text:
        return datetime.now().strftime('%Y-%m-%d')
    
    return text[:20] if text.strip() else None


# === 搜狗链接解码 ===

def decode_sogou_url(sogou_url: str) -> str:
    """
    从搜狗搜索结果URL中提取原始文章链接
    
    搜狗搜索结果页面的链接格式有两种:
    1. 搜狗跳转链接: /link?url=xxx&type=2&query=...
    2. 搜狗重定向: url=http%3A%2F%2Fmp.weixin.qq.com%2F...
    
    如果解析失败，返回原始URL
    """
    if not sogou_url:
        return ''
    
    # 如果是绝对URL直接返回
    if sogou_url.startswith('http://') or sogou_url.startswith('https://'):
        # 清掉sogou的query参数（如果是sogou链接）
        if 'sogou.com/link' in sogou_url or 'weixin.sogou.com' in sogou_url:
            pass  # 继续尝试解码
        else:
            return sogou_url
    
    # 尝试从sogou的/link?url=格式中提取
    from urllib.parse import unquote, parse_qs, urlparse
    try:
        if 'url=' in sogou_url:
            parsed = urlparse(sogou_url)
            params = parse_qs(parsed.query)
            if 'url' in params:
                decoded = unquote(params['url'][0])
                if decoded.startswith('http'):
                    return decoded
    except Exception:
        pass
    
    # 默认返回原始URL
    return sogou_url


# === 搜狗搜索结果解析 ===

def parse_sogou_results(html: str) -> list[dict]:
    """
    从搜狗微信搜索结果HTML中解析文章
    
    Returns:
        [{title, url, summary, publish_date, source_account}, ...]
    """
    items = []
    
    # 检查是否被拦截
    if any(kw in html for kw in ['验证码', 'antispider', '安全验证', '访问过于频繁']):
        return []
    
    # 提取 txt-box 块
    blocks = re.findall(r'<div class="txt-box">(.*?)</div>', html, re.DOTALL)
    
    for block in blocks:
        # 标题+链接
        title_match = re.search(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', block, re.DOTALL)
        if not title_match:
            continue
        
        raw_url = title_match.group(1).strip()
        title = clean_html(title_match.group(2))
        if not title:
            continue
        
        # 解码
        url = decode_sogou_url(raw_url)
        
        # 摘要
        summary_match = re.search(r'<p class="txt-info"[^>]*>(.*?)</p>', block, re.DOTALL)
        summary = clean_html(summary_match.group(1)) if summary_match else ''
        
        # 发布日期
        time_match = re.search(r'<span class="s2">(.*?)</span>', block, re.DOTALL)
        raw_date = time_match.group(1).strip() if time_match else ''
        publish_date = parse_sogou_date(raw_date)
        
        # 公众号名称（搜狗结果中可能没有，有则在标题前面的a标签里）
        account_match = re.search(r'<a[^>]+account[^>]+>(.*?)</a>', block, re.DOTALL)
        source_account = clean_html(account_match.group(1)) if account_match else ''
        
        items.append({
            'title': title,
            'url': url,
            'summary': summary[:300],
            'publish_date': publish_date,
            'source_account': source_account,
        })
    
    return items
