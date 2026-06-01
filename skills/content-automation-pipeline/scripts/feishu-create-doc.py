#!/usr/bin/env python3
"""Convert a markdown article to a Feishu (Lark) document.

Usage:
    python3 scripts/feishu-create-doc.py <markdown_file>

Reads Feishu credentials from /opt/data/.env (FEISHU_APP_ID + FEISHU_APP_SECRET).
Outputs the doc link to stdout.

Supports:
  - # title → doc title
  - ## heading → heading2 block (type 4)
  - --- → divider (type 22)
  - **bold** → bold text_element_style
  - *italic* → italic text_element_style
  - > quote → bold+italic text (type 15/16 are broken in Feishu API)
"""
import json, re, urllib.request, sys, os

ENV_PATH = "/opt/data/.env"

def load_env():
    """Load FEISHU_APP_ID and FEISHU_APP_SECRET from .env file."""
    app_id = app_secret = None
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line.startswith("FEISHU_APP_ID="):
                app_id = line.split("=", 1)[1].strip()
            elif line.startswith("FEISHU_APP_SECRET="):
                app_secret = line.split("=", 1)[1].strip()
    if not app_id or not app_secret:
        raise RuntimeError("FEISHU_APP_ID or FEISHU_APP_SECRET not found in .env")
    return app_id, app_secret

# ── Auth ──
def get_token(app_id, app_secret):
    data = json.dumps({"app_id": app_id, "app_secret": app_secret}).encode()
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        data=data,
        headers={"Content-Type": "application/json"}
    )
    resp = json.loads(urllib.request.urlopen(req).read())
    assert resp["code"] == 0, f"Auth failed: {resp}"
    return resp["tenant_access_token"]

# ── Create doc ──
def create_doc(token, title):
    data = json.dumps({"title": title}).encode()
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/docx/v1/documents",
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    )
    resp = json.loads(urllib.request.urlopen(req).read())
    assert resp["code"] == 0, f"Create doc failed: {resp}"
    return resp["data"]["document"]["document_id"]

# ── Parse inline formatting ──
def parse_inline(text):
    """Parse **bold** and *italic* within a line into Feishu elements."""
    elements = []
    parts = re.split(r'(\*\*(.+?)\*\*)', text)
    i = 0
    while i < len(parts):
        if parts[i].startswith('**') and parts[i].endswith('**'):
            content = parts[i][2:-2]
            if content:
                elements.append({
                    "text_run": {
                        "content": content,
                        "text_element_style": {"bold": True}
                    }
                })
        else:
            segment = parts[i]
            italic_parts = re.split(r'(\*(.+?)\*)', segment)
            j = 0
            while j < len(italic_parts):
                p = italic_parts[j]
                if p.startswith('*') and p.endswith('*') and len(p) > 2:
                    content = p[1:-1]
                    if content:
                        elements.append({
                            "text_run": {
                                "content": content,
                                "text_element_style": {"italic": True}
                            }
                        })
                else:
                    if p:
                        elements.append({
                            "text_run": {"content": p}
                        })
                j += 1
        i += 1
    return elements if elements else [{"text_run": {"content": text}}]

# ── Markdown to Blocks ──
def md_to_blocks(markdown_text):
    """Convert markdown content to Feishu block list."""
    blocks = []
    lines = markdown_text.strip().split('\n')

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if stripped == '---':
            blocks.append({"block_type": 22, "divider": {}})
            i += 1
            continue

        # H2 heading
        if stripped.startswith('## '):
            content = stripped[3:].strip()
            blocks.append({
                "block_type": 4,
                "heading2": {
                    "elements": [{"text_run": {"content": content}}]
                }
            })
            i += 1
            continue

        # H3 heading
        if stripped.startswith('### '):
            content = stripped[4:].strip()
            blocks.append({
                "block_type": 5,
                "heading3": {
                    "elements": [{"text_run": {"content": content}}]
                }
            })
            i += 1
            continue

        # H1 (skip — used as doc title)
        if stripped.startswith('# '):
            i += 1
            continue

        # Bullet list
        if stripped.startswith('- ') or stripped.startswith('* '):
            text = stripped[2:]
            elements = parse_inline(text)
            blocks.append({
                "block_type": 12,
                "bullet": {"elements": elements}
            })
            i += 1
            continue

        # Blockquote → text block with bold+italic style (Feishu API type 15 broken, use text blocks instead)
        if stripped.startswith('> '):
            text = stripped[2:]
            blocks.append({
                "block_type": 2,
                "text": {
                    "elements": [{"text_run": {
                        "content": text,
                        "text_element_style": {"bold": True, "italic": True}
                    }}],
                    "style": {}
                }
            })
            i += 1
            continue

        # Multi-line paragraph
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            next_line = lines[i].strip()
            if not next_line or next_line.startswith('#') or next_line.startswith('> ') or next_line == '---':
                break
            para_lines.append(next_line)
            i += 1

        para_text = ''.join(para_lines)
        elements = parse_inline(para_text)
        blocks.append({
            "block_type": 2,
            "text": {
                "elements": elements,
                "style": {}
            }
        })

    return blocks

# ── Write blocks to doc (batched, 50 per batch) ──
def write_blocks(token, doc_id, blocks, batch_size=50):
    for start in range(0, len(blocks), batch_size):
        batch = blocks[start:start+batch_size]
        url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children"
        data = json.dumps({"children": batch}).encode()
        req = urllib.request.Request(url, data=data, headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        })
        resp = json.loads(urllib.request.urlopen(req).read())
        assert resp["code"] == 0, f"Write blocks {start}-{start+len(batch)} failed: {resp}"

# ── Main ──
def main():
    if len(sys.argv) < 2:
        print("Usage: python3 feishu-create-doc.py <markdown_file>", file=sys.stderr)
        sys.exit(1)

    md_path = sys.argv[1]
    if not os.path.exists(md_path):
        print(f"File not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract title from first # line
    title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else os.path.splitext(os.path.basename(md_path))[0]
    print(f"📄 Title: {title}", file=sys.stderr)
    print(f"📏 Size: {len(content)} chars", file=sys.stderr)

    app_id, app_secret = load_env()
    blocks = md_to_blocks(content)
    print(f"📦 Blocks: {len(blocks)}", file=sys.stderr)

    token = get_token(app_id, app_secret)
    doc_id = create_doc(token, title)
    write_blocks(token, doc_id, blocks)
    print(f"🔗 https://bytedance.feishu.cn/docx/{doc_id}")
    print(f"📋 {doc_id}")

if __name__ == "__main__":
    main()
