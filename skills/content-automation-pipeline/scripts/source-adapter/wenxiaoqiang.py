#!/usr/bin/env python3
"""
文小墙 素材源适配器

采集源: 社区文化墙设计方法论公众号
策略:   browser → HTTP fallback
排期:   ondemand
"""

import asyncio
import json
import subprocess

try:
    from _sogou_utils import parse_sogou_results
except ImportError:
    from source_adapter._sogou_utils import parse_sogou_results

ADAPTER_ID = 'wenxiaoqiang'
ADAPTER_NAME = '文小墙'
ADAPTER_PLATFORM = 'weixin'
ADAPTER_STRATEGY = 'browser'
ADAPTER_SCHEDULE = 'ondemand'
ADAPTER_DESCRIPTION = '社区文化墙设计方法论公众号'
ADAPTER_ICON = '🧱'

SEARCH_KEYWORD = '文小墙'
DEFAULT_TAGS = ['社区文化墙', '文化营造', '社区设计']


def make_item(title: str, url: str, summary: str = '', publish_date=None):
    return {
        'title': title, 'url': url, 'summary': (summary or '')[:300],
        'source_id': ADAPTER_ID, 'source_name': ADAPTER_NAME,
        'content_type': 'article', 'tags': DEFAULT_TAGS,
        'publish_date': publish_date,
    }


def _try_http(limit: int) -> list[dict]:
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
    limit = min(ctx.limit, 10)
    await ctx.log('info', f'开始采集 {ADAPTER_NAME} (limit={limit})')
    items = _try_http(limit)
    if items:
        await ctx.log('info', f'获取 {len(items)} 条')
        return items
    await ctx.log('warn', '未获取到数据，需手动采集')
    return []
