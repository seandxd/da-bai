#!/usr/bin/env python3
"""
白泽 · 一键存草稿脚本 v2（登录→填内容→保存，浏览器常开）

用法：
  cd ~/publishing-system
  PYTHONUNBUFFERED=1 /c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python \\
    scripts/one-shot-draft.py --title "文章标题" --content-file 文章.md

关键原则：
  1. 连接已有 Chrome（connect_over_cdp），不杀已有 session
  2. 只操作 editors[1]（第2个 ProseMirror 编辑器），不动 editors[0]
  3. 标题用 textarea#title + 逐字符 input 事件
  4. 正文用 ClipboardEvent 粘贴 HTML
  5. 保存后浏览器保持打开

陷阱：
  - 粘贴到 editors[0] 会污染标题框
  - 不要 inline font-size 样式
  - 标题框被污染时需清空重填
  - 必须先有 Chrome 在 --remote-debugging-port=9222 运行
"""

import json
import re
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))
os.chdir(str(PROJECT))

from src.brand.baize import markdown_to_wechat_with_brand


def log(msg):
    print(msg, flush=True)


def fill_title(page, title_text):
    """填标题：textarea#title + 逐字符 input 事件触发 Vue。"""
    result = page.evaluate(f"""
        (() => {{
            const ta = document.querySelector('textarea#title');
            if (!ta) return 'NO_INPUT';
            ta.value = '';
            ta.dispatchEvent(new Event('input', {{bubbles: true}}));
            const text = {json.dumps(title_text)};
            for (let i = 0; i < text.length; i++) {{
                ta.value = text.substring(0, i + 1);
                ta.dispatchEvent(new Event('input', {{bubbles: true}}));
            }}
            ta.dispatchEvent(new Event('change', {{bubbles: true}}));
            return 'OK: ' + ta.value;
        }})()
    """)
    log(f"  📝 标题: {result}")
    return result


def check_title(page):
    """检查标题框是否被污染。"""
    val = page.evaluate("""
        document.querySelector('textarea#title')?.value || 'EMPTY'
    """)
    return val, len(val)


def fill_body_prosemirror(page, html_content):
    """填正文：只粘贴到第2个 ProseMirror 编辑器（索引1）。"""
    result = page.evaluate(f"""
        (() => {{
            const editors = document.querySelectorAll('.ProseMirror');
            if (editors.length < 2) return {{success: false, reason: '不足2个编辑器', count: editors.length}};

            // 只操作编辑器 #1（正文编辑器），不动 #0
            const editor = editors[1];
            const beforeLen = (editor.textContent || '').length;
            editor.innerHTML = '';
            editor.focus();

            const html = {json.dumps(html_content)};
            const dt = new DataTransfer();
            dt.setData('text/html', html);
            dt.setData('text/plain', html.replace(/<[^>]+>/g, '').trim());
            editor.dispatchEvent(new ClipboardEvent('paste', {{
                clipboardData: dt, bubbles: true, cancelable: true
            }}));

            return new Promise(r => setTimeout(() => {{
                const textLen = (editor.textContent || '').length;
                r({{
                    success: textLen > 50,
                    textLen: textLen,
                    htmlLen: (editor.innerHTML || '').length,
                    beforeLen: beforeLen
                }});
            }}, 800));
        }})()
    """)
    return result


def click_save(page):
    """找到文字为"保存为草稿"的按钮并点击。"""
    result = page.evaluate("""
        (() => {
            for (const tag of ['a', 'button', 'span']) {
                const els = document.querySelectorAll(tag);
                for (const el of els) {
                    if (el.textContent.trim() === '保存为草稿') {
                        el.click();
                        return 'CLICKED: ' + tag;
                    }
                }
            }
            return 'NOT_FOUND';
        })()
    """)
    return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description='白泽 · 一键存草稿脚本')
    parser.add_argument('--title', required=True, help='文章标题')
    parser.add_argument('--content-file', help='文章 Markdown 文件路径')
    parser.add_argument('--content', help='文章正文（直接传文本）')
    parser.add_argument('--author', default='白泽造物', help='作者名')
    parser.add_argument('--port', type=int, default=9222, help='Chrome CDP 端口')
    args = parser.parse_args()

    # 读取正文
    content = args.content
    if args.content_file:
        content = Path(args.content_file).read_text(encoding='utf-8')
    if not content:
        log('❌ 需要 --content 或 --content-file')
        return 1

    # 品牌渲染 → 微信 HTML（无 font-size 样式，让微信默认处理）
    log('🔄 品牌渲染中...')
    html_content = markdown_to_wechat_with_brand(
        content, add_header_footer=True, title=args.title
    )
    log(f'   品牌HTML: {len(html_content)} 字符')

    with sync_playwright() as p:
        # 连接已有 Chrome，不杀 session
        log('🔗 连接 Chrome...')
        try:
            browser = p.chromium.connect_over_cdp(f'http://127.0.0.1:{args.port}')
        except Exception as e:
            log(f'❌ 连接失败: {e}')
            log('   请先以 --remote-debugging-port=9222 启动 Chrome')
            return 1

        context = browser.contexts[0]

        # 找已有微信页面或创建新标签
        page = None
        for pg in context.pages:
            if 'mp.weixin.qq.com' in pg.url:
                page = pg
                break
        if not page:
            page = context.new_page()

        page.bring_to_front()

        # 导航到新建图文
        log('🧭 导航到新建图文...')
        token_match = re.search(r'token=(\d+)', page.url)
        token = token_match.group(1) if token_match else ''
        draft_url = (
            f'https://mp.weixin.qq.com/cgi-bin/appmsg'
            f'?t=media/appmsg_edit&action=edit&type=10&isMul=0&isNew=1&token={token}'
        )
        page.goto(draft_url, wait_until='domcontentloaded', timeout=30000)
        time.sleep(3)

        # 检查是否已登录
        url_check = page.url
        if '请登录' in page.title() or 'login' in url_check:
            log('🔴 未登录，请在浏览器中扫码')
            input('   扫码后按 Enter 继续...')
            page.goto(draft_url, wait_until='domcontentloaded', timeout=30000)
            time.sleep(3)

        # ── 填标题 ──
        log('\n📝 填写标题...')
        fill_title(page, args.title)
        time.sleep(0.5)

        # ── 验证标题未被污染 ──
        title_val, tlen = check_title(page)
        if tlen > 100:
            log(f'  ⚠️ 标题被污染 ({tlen}字)，清空重填...')
            fill_title(page, args.title)
            time.sleep(0.5)
            title_val, tlen = check_title(page)
            log(f'  重填后: {title_val[:30]}... ({tlen}字)')

        # ── 填正文 ──
        log('📄 填写正文（ClipboardEvent → ProseMirror #1）...')
        body_result = fill_body_prosemirror(page, html_content)
        log(f'  {json.dumps(body_result)}')

        time.sleep(1)

        # ── 再次验证标题 ──
        _, tlen = check_title(page)
        if tlen > 100:
            log(f'  ❌ 标题又被污染了 ({tlen}字)')
            # 可能是编辑器#0的问题，清空编辑器#0
            page.evaluate("""
                document.querySelectorAll('.ProseMirror')[0].innerHTML = '';
            """)
            fill_title(page, args.title)

        # ── 保存 ──
        log('💾 保存为草稿...')
        save_result = click_save(page)
        log(f'  {save_result}')
        time.sleep(3)

        # ── 最终检查 ──
        log('\n📋 最终检查...')
        final = page.evaluate("""
            () => {
                const editors = document.querySelectorAll('.ProseMirror');
                const title = document.querySelector('textarea#title')?.value || '';
                let bodyLen = 0;
                if (editors.length >= 2) {
                    bodyLen = (editors[1].textContent || '').length;
                }
                return {
                    title: title.substring(0, 30),
                    titleLen: title.length,
                    bodyLen: bodyLen,
                };
            }
        """)
        log(f'  标题: {final.get("title","")} ({final.get("titleLen",0)}字)')
        log(f'  正文: {final.get("bodyLen",0)} 字')

        if final.get('titleLen', 0) <= 64 and final.get('bodyLen', 0) > 100:
            log('\n✅ 草稿已保存！请在浏览器中查看和确认')
        elif final.get('titleLen', 0) > 64:
            log('\n⚠️ 标题似乎被污染了，请手动检查')
        else:
            log('\n⚠️ 正文可能没填进去，请手动检查')

        # 保持浏览器打开
        log('\n🔵 浏览器保持打开中...')
        try:
            while True:
                time.sleep(30)
        except KeyboardInterrupt:
            log('\n👋 脚本已停止')

    return 0


if __name__ == '__main__':
    import os
    os.environ['PYTHONUNBUFFERED'] = '1'
    sys.exit(main())
