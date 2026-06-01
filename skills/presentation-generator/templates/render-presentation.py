#!/usr/bin/env python3
"""
交互式网页PPT渲染器 — 把内容转成自包含HTML

用法：
  python3 render-presentation.py <content-json> <output-html>

输入content-json格式：
  [
    {"title": "页标题", "content": "正文（支持**加粗**\\n\\n分段）", "notes": "演讲备注"},
    ...
  ]

可配置变量：
  - 配色风格（deep/light/warm/green/purple/amber/emerald/slate）
  - 是否强制手机全屏
  - 是否显示页码
"""
import json, sys, os
from datetime import datetime

# 配色方案
THEMES = {
    "deep": {
        "bg_start": "#0a0a1a",
        "bg_end": "#1a1a2e",
        "text": "#e8e8f0",
        "accent": "#8b5cf6",
        "accent2": "#f59e0b",
        "muted": "#9ca3af",
    },
    "light": {
        "bg_start": "#ffffff",
        "bg_end": "#f8fafc",
        "text": "#1e293b",
        "accent": "#6366f1",
        "accent2": "#f59e0b",
        "muted": "#64748b",
    },
    "warm": {
        "bg_start": "#2d1810",
        "bg_end": "#4a2c1a",
        "text": "#f5e6d3",
        "accent": "#d97706",
        "accent2": "#ea580c",
        "muted": "#a89a8f",
    },
    "green": {
        "bg_start": "#0d2818",
        "bg_end": "#1a3a2a",
        "text": "#d1fae5",
        "accent": "#34d399",
        "accent2": "#fbbf24",
        "muted": "#6ee7b7",
    },
    # Legacy themes from baize-ip-demo (2026-05-19)
    "purple": {
        "bg_start": "#0f0c29",
        "bg_mid": "#302b63",
        "bg_end": "#24243e",
        "text": "#e9d5ff",
        "accent": "#a855f7",
        "accent2": "#c084fc",
        "muted": "#a78bfa",
    },
    "amber": {
        "bg_start": "#1c1917",
        "bg_mid": "#292524",
        "bg_end": "#1c1917",
        "text": "#fde68a",
        "accent": "#f59e0b",
        "accent2": "#fbbf24",
        "muted": "#d97706",
    },
    "emerald": {
        "bg_start": "#022c22",
        "bg_mid": "#064e3b",
        "bg_end": "#022c22",
        "text": "#a7f3d0",
        "accent": "#10b981",
        "accent2": "#34d399",
        "muted": "#6ee7b7",
    },
    "slate": {
        "bg_start": "#0f172a",
        "bg_mid": "#1e293b",
        "bg_end": "#0f172a",
        "text": "#c7d2fe",
        "accent": "#6366f1",
        "accent2": "#818cf8",
        "muted": "#94a3b8",
    },
}

STYLES = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif; overflow: hidden; height: 100vh; }
.slide { position: absolute; top: 0; left: 0; width: 100%; height: 100%; display: flex; flex-direction: column; 
         justify-content: center; align-items: center; padding: 5% 8%; 
         background: linear-gradient(135deg, {bg_start}, {bg_end}); color: {text};
         opacity: 0; transition: opacity 0.4s ease; overflow-y: auto; }
.slide.active { opacity: 1; z-index: 10; }
.slide h1 { font-size: clamp(1.8rem, 5vw, 3.2rem); margin-bottom: 1rem; text-align: center; font-weight: 700; }
.slide h2 { font-size: clamp(1.3rem, 3vw, 2rem); margin-bottom: 0.8rem; color: {accent}; font-weight: 600; }
.slide h3 { font-size: clamp(1rem, 2.5vw, 1.4rem); margin-bottom: 0.6rem; color: {accent2}; }
.slide p, .slide li { font-size: clamp(0.9rem, 2vw, 1.2rem); line-height: 1.7; margin-bottom: 0.6rem; }
.slide ul, .slide ol { margin-left: 1.5rem; margin-bottom: 1rem; width: 100%; max-width: 800px; }
.slide strong { color: {accent2}; }
.slide em { color: {muted}; }
.slide .subtitle { color: {muted}; font-size: clamp(0.8rem, 1.8vw, 1rem); max-width: 700px; text-align: center; }
.slide .page-num { position: absolute; bottom: 1.5rem; right: 2rem; font-size: 0.75rem; color: {muted}; }
.slide .notes-icon { position: absolute; bottom: 1.5rem; left: 2rem; cursor: pointer; opacity: 0.5; font-size: 0.75rem; }
.slide .notes-icon:hover { opacity: 1; }
.slide .notes-box { position: absolute; bottom: 3rem; left: 2rem; right: 2rem; background: rgba(0,0,0,0.6); 
                     padding: 1rem; border-radius: 8px; font-size: 0.85rem; display: none; border: 1px solid {accent}; }
.slide .notes-box.show { display: block; }
.nav { position: fixed; bottom: 2rem; left: 50%; transform: translateX(-50%); z-index: 100; display: flex; gap: 1rem; }
.nav button { background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); color: {text}; 
              padding: 0.5rem 1.2rem; border-radius: 999px; cursor: pointer; font-size: 0.9rem; backdrop-filter: blur(8px); }
.nav button:hover { background: rgba(255,255,255,0.2); }
.nav .page-indicator { color: {muted}; font-size: 0.8rem; display: flex; align-items: center; padding: 0 0.5rem; }
.data-card { background: rgba(255,255,255,0.05); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.1); 
             margin-bottom: 0.8rem; width: 100%; max-width: 700px; }
.data-card .big-num { font-size: clamp(1.8rem, 5vw, 3rem); font-weight: 700; color: {accent}; }
.data-card .label { font-size: 0.85rem; color: {muted}; }
@media (max-width: 768px) { .slide { padding: 5% 6%; } }
"""

def render(slides, theme="deep", output_path="presentation.html"):
    t = THEMES.get(theme, THEMES["deep"])
    css = STYLES.format(**t)
    
    slides_html = ""
    for i, s in enumerate(slides):
        content = s["content"].replace("\n", "<br>")
        # Convert simple markdown
        import re
        content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
        content = re.sub(r'\*(.*?)\*', r'<em>\1</em>', content)
        content = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', content, flags=re.M)
        content = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', content, flags=re.M)
        content = re.sub(r'^- (.*?)$', r'<li>\1</li>', content, flags=re.M)
        # Wrap consecutive <li> in <ul>
        content = re.sub(r'(<li>.*?</li>)\n(<li>)', r'\1\2', content)
        content = re.sub(r'((?:<li>.*?</li>)+)', r'<ul>\1</ul>', content)
        
        notes_html = ""
        if s.get("notes"):
            nid = f"notes_{i}"
            notes_html = f"""
            <div class="notes-icon" onclick="toggleNotes('{nid}')">📝</div>
            <div class="notes-box" id="{nid}">{s['notes']}</div>
            """
        
        slides_html += f"""
        <div class="slide {'active' if i==0 else ''}" id="slide_{i}">
            <h1>{s['title']}</h1>
            <div style="max-width:800px;width:100%;text-align:center;{'margin-top:1rem' if i>0 else 'margin-top:0.5rem'}">
                {content}
            </div>
            <div class="page-num">{i+1}/{len(slides)}</div>
            {notes_html}
        </div>
        """
    
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Presentation</title>
<style>{css}</style>
</head>
<body>
{slides_html}
<div class="nav">
    <button onclick="prevSlide()">◀</button>
    <span class="page-indicator" id="pageIndicator">1 / {len(slides)}</span>
    <button onclick="nextSlide()">▶</button>
</div>
<script>
let cur = 0, total = {len(slides)};
function showSlide(n) {{
    document.querySelectorAll('.slide').forEach(s => s.classList.remove('active'));
    document.getElementById('slide_' + n).classList.add('active');
    document.getElementById('pageIndicator').textContent = (n+1) + ' / ' + total;
}}
function nextSlide() {{ if (cur < total - 1) {{ cur++; showSlide(cur); }} }}
function prevSlide() {{ if (cur > 0) {{ cur--; showSlide(cur); }} }}
window.addEventListener('keydown', e => {{ if (e.key === 'ArrowRight' || e.key === 'ArrowDown') nextSlide(); if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') prevSlide(); }});
let touchX = 0; window.addEventListener('touchstart', e => {{ touchX = e.touches[0].clientX; }});
window.addEventListener('touchend', e => {{ let diff = touchX - e.changedTouches[0].clientX; if (diff > 50) nextSlide(); if (diff < -50) prevSlide(); }});
function toggleNotes(id) {{ document.getElementById(id).classList.toggle('show'); }}
</script>
</body>
</html>"""
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ PPT已生成: {output_path}")
    return output_path

if __name__ == "__main__":
    if len(sys.argv) > 2:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            slides = json.load(f)
        render(slides, sys.argv[3] if len(sys.argv) > 3 else "deep", sys.argv[2])
    else:
        # demo mode
        demo = [
            {"title": "白泽造物 · 文化IP数智活化", "content": "新五感重塑文化生命力\\n\\n---\\n\\n**存在感** \\n**原生感** \\n**松弛感** \\n**氛围感** \\n**社交感**", "notes": "开场介绍五感框架，停留3秒"},
            {"title": "案例：敦煌数字藏经洞", "content": "**1400万** 首月访问量\\n**25分钟** 平均停留时长（行业平均3倍）\\n**50+** 国家和地区覆盖", "notes": "重点讲25分钟这个数据，对比行业平均"},
            {"title": "产品线推荐", "content": "**触身历史课程包** ¥1.98-4.8万\\n**AI文创工作坊** ¥6.8-9.8万\\n**年度顾问** ¥6-18万/年", "notes": "根据客户预算推荐对应产品线"},
        ]
        render(demo, "deep", "/tmp/demo-presentation.html")
