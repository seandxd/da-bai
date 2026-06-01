#!/usr/bin/env python3
"""
白泽内容资产诊断系统 V1.2
========================
基于21项指标的在地文化内容传播与资产化评估模型
支持文章类型选择：传播型(spread)、权威型(authority)、混合型(mixed)

三种模式：
  1. stress  ── 内部质检模式（简洁输出，适合AI写稿后快速检测）
  2. report  ── 报告输出模式（品牌化HTML报告，含雷达图+评分卡+诊断）【默认】
  3. compare ── 对比模式（客户原稿 vs 白泽优化稿，评分跃升可视化）

用法：
  python stress_test.py article.md                          # 默认report + spread
  python stress_test.py --type authority article.md          # 权威型检测
  python stress_test.py --mode stress --type spread article.md
  python stress_test.py --mode report --type authority article.md -o report.html
  python stress_test.py --mode compare a.md b.md -o compare.html

外部依赖：
  pip install matplotlib numpy    # 雷达图生成（report模式）
"""

import re
import sys
import os
import argparse
from datetime import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional


# ============================================================================
# 核心数据结构
# ============================================================================

@dataclass
class ArticleInput:
    title: str
    content: str
    source_label: str = "原文"

    @classmethod
    def from_file(cls, path: str, label: str = "原文") -> "ArticleInput":
        with open(path, 'r', encoding='utf-8') as f:
            raw = f.read()
        lines = raw.strip().split('\n')
        title = ""
        content = raw
        for i, line in enumerate(lines):
            if line.strip().startswith('# '):
                title = line.strip().replace('# ', '')
                content = '\n'.join(lines[i+1:])
                break
        return cls(title=title or os.path.splitext(os.path.basename(path))[0],
                    content=content, source_label=label)

    @classmethod
    def from_string(cls, text: str, label: str = "输入", given_title: str = "") -> "ArticleInput":
        lines = text.strip().split('\n')
        title = given_title
        content = text
        for i, line in enumerate(lines):
            if line.strip().startswith('# '):
                title = line.strip().replace('# ', '')
                content = '\n'.join(lines[i+1:])
                break
        return cls(title=title or "未命名文章", content=content, source_label=label)


@dataclass
class DiagnosisResult:
    """一次诊断的全部结果"""
    # 21项明细得分
    items: Dict[str, bool] = field(default_factory=dict)
    # 5大前台维度（0-100分）
    dimensions: Dict[str, float] = field(default_factory=dict)
    # 总分 (0-21)
    score: int = 0
    # 源信息
    source_label: str = ""


# ============================================================================
# 21项评分引擎
# ============================================================================

# 文章类型标签
ARTICLE_TYPE_SPREAD = "spread"      # 传播型：情感钩子/数据/反差
ARTICLE_TYPE_AUTHORITY = "authority"  # 权威型：现场入口/判断感/发现过程
ARTICLE_TYPE_MIXED = "mixed"         # 混合型


def diagnose_spread(article: ArticleInput) -> DiagnosisResult:
    """传播型21项检测"""
    title = article.title
    content = article.content
    result = DiagnosisResult(source_label=article.source_label)

    # === ① 标题压力测试 (T1-T5) —— 传播型 ===
    emotion_words = ['泪目','感动','震撼','原来','竟然','秘密','真相','罕见','绝密','惊人','没想到','惊了']
    result.items['T1'] = any(w in title for w in emotion_words)

    numbers = re.findall(r'\d{3,}', title)
    result.items['T2'] = len(numbers) >= 1

    region_keywords = ['人','的','在','故事','记忆','往事','风物','秘境','声色']
    result.items['T3'] = any(w in title for w in region_keywords) and len(title) >= 3

    contrast_words = ['竟然','原来','其实','为何','怎么','秘密','真相','反差']
    result.items['T4'] = any(w in title for w in contrast_words)

    social_keywords = ['记忆','故事','独家','亲历','实录','图鉴','指南','地图','手册']
    result.items['T5'] = any(w in title for w in social_keywords)

    # === ② 开头压力测试 (O1-O4) ===
    first_300 = content[:300] if content else ""

    bad_openings = ['近年来','随着','众所周知','在当今','本文','现如今','在当前','本文将从']
    result.items['O1'] = not any(w in first_300[:150] for w in bad_openings)

    has_people = any(w in first_300 for w in ['说','道','“','"', '叫','喊','问','答'])
    result.items['O2'] = has_people

    has_hook = '?' in first_300 or '？' in first_300 or '……' in first_300 or '——' in first_300
    result.items['O3'] = has_hook

    emotion_content = ['泪','哭','笑','感动','震撼','惊','痛','恨','爱','骄傲','自豪','心疼','叹息']
    result.items['O4'] = any(w in first_300 for w in emotion_content)

    _run_common_checks(article, result, content)

    return result


def diagnose_authority(article: ArticleInput) -> DiagnosisResult:
    """权威型21项检测（标题5项替换为场景入口型检测）"""
    title = article.title
    content = article.content
    result = DiagnosisResult(source_label=article.source_label)

    # === ① 标题压力测试 (AT1-AT5) —— 权威型 ===
    # AT1 现场入口：标题中含具体场景/人物/地点/事件，而非纯观点
    scene_words = ['一个','一位','一家','一座','一家','一间','一回','一次','一天','一晚','有个人']
    result.items['AT1'] = any(w in title for w in scene_words)

    # AT2 判断感：有"我意识到/我发现/我观察到"这类正在发生的思考感
    thinking_words = ['意识到','发现','观察到','开始','感觉','意识到']
    result.items['AT2'] = any(w in title for w in thinking_words)

    # AT3 邀请感：标题暗示"一起发现"而非"我告诉你"
    invite_markers = ['为什么','怎么','如何','什么','？','?' ,'吧','吧，']
    result.items['AT3'] = any(w in title for w in invite_markers)

    # AT4 具体锚点：有可触摸的细节（具体名词/数字/地点）
    has_detail = bool(re.search(r'\d+', title)) or any(w in title for w in ['社区','古镇','老街','村子','老人','老板','茶馆','牌子'])
    result.items['AT4'] = has_detail

    # AT5 克制感：标题不过度承诺，不用情绪流量词
    emotion_bait = ['泪目','惊呆','震撼','太牛了','绝了','疯了','哭了','沸腾']
    result.items['AT5'] = not any(w in title for w in emotion_bait)

    # === ② 开头压力测试 (O1-O5) —— 权威型新增O5 ===
    first_300 = content[:300] if content else ""

    bad_openings = ['近年来','随着','众所周知','在当今','本文','现如今','在当前','本文将从']
    result.items['O1'] = not any(w in first_300[:150] for w in bad_openings)

    has_people = any(w in first_300 for w in ['说','道','“','"', '叫','喊','问','答'])
    result.items['O2'] = has_people

    has_hook = '?' in first_300 or '？' in first_300 or '……' in first_300 or '——' in first_300
    result.items['O3'] = has_hook

    emotion_content = ['泪','哭','笑','感动','震撼','惊','痛','恨','爱','骄傲','自豪','心疼','叹息']
    result.items['O4'] = any(w in first_300 for w in emotion_content)

    # O5 发现过程：开篇是"正在发生的观察"而非"已经形成的判断"
    # 如果第一句话是判断句（"XX的真正问题是"或"XX的本质是"结构），判失败
    first_para = content[:200] if content else ""
    conclusion_openers = ['的真正问题','的本质上','的核心是','的关键是','的根本原因','的真相是']
    result.items['O5'] = not any(w in first_para[:100] for w in conclusion_openers)

    _run_common_checks(article, result, content)

    return result


def diagnose_mixed(article: ArticleInput) -> DiagnosisResult:
    """混合型：同时跑传播型和权威型的检测，取综合评分"""
    spread_result = diagnose_spread(article)
    auth_result = diagnose_authority(article)
    result = DiagnosisResult(source_label=article.source_label)

    # 取传播型的T1-T5和权威型的AT1-AT5，都保留
    for k, v in spread_result.items.items():
        result.items[k] = v
    for k, v in auth_result.items.items():
        result.items[k] = v

    # 计分：取所有items
    result.score = sum(1 for v in result.items.values() if v)
    return result


def _run_common_checks(article: ArticleInput, result: DiagnosisResult, content: str):
    """传播型和权威型共用的结构/情感/身份检测"""
    # === ③ 结构压力测试 (S1-S4) ===
    paragraphs = content.split('\n\n')
    paragraphs = [p for p in paragraphs if len(p.strip()) > 20]

    long_paras = [p for p in paragraphs if len(p) > 500]
    result.items['S1'] = len(long_paras) == 0

    sentences = content.split('。')
    concept_counts = {}
    for s in sentences:
        for concept in ['在地文化','IP活化','AI','内容','系统','方法论','工具','赋能']:
            if concept in s:
                concept_counts[concept] = concept_counts.get(concept, 0) + 1
    repeated = [c for c, n in concept_counts.items() if n > 4]
    result.items['S2'] = len(repeated) == 0

    short_sentences = [s for s in sentences if 5 < len(s) < 30]
    result.items['S3'] = len(short_sentences) >= 3

    last_200 = content[-200:] if len(content) > 200 else content
    bad_endings = ['综上所述','总而言之','总之','以上就是','本文介绍了','以上就是本文']
    result.items['S4'] = not any(w in last_200 for w in bad_endings)

    # === ④ 情感压力测试 (E1-E4) ===
    small_things = ['一封','一件','一个','一张','一把','一本','一只','一座','一条','一块']
    result.items['E1'] = any(w in content for w in small_things)

    memory_words = ['记得','小时候','那年','曾经','想起','回忆','记忆','那时候']
    result.items['E2'] = any(w in content for w in memory_words)

    reversal_words = ['没想到','原来','竟然','却发现','然而','但','却']
    result.items['E3'] = any(w in content for w in reversal_words)

    social_identity = ['我们','大家','国人','所有人','千万','亿','每个']
    result.items['E4'] = any(w in content[:500] for w in social_identity)

    # === ⑤ 身份认同压力测试 (I1-I4) ===
    praise_words = ['唯一','最','首个','首创','独一无二','全国','世界','第一']
    result.items['I1'] = any(w in content for w in praise_words)

    knowledge_words = ['发现','揭秘','原来如此','真相','内幕','首次','披露','独家']
    result.items['I2'] = any(w in content[:1000] for w in knowledge_words)

    share_words = ['值得','推荐','收藏','转发','分享','告诉朋友','必须看']
    result.items['I3'] = any(w in content[-500:] for w in share_words)

    invite_words = ['投稿','留言','评论','参与','打卡','关注','在看','点赞','互动']
    result.items['I4'] = any(w in content[-500:] for w in invite_words)

    # === 计分 ===
    result.score = sum(1 for v in result.items.values() if v)

    # === 计算5大前台维度 ===
    # ① 被看见力
    # 判断用了哪套标题检测
    has_spread_titles = any(k in result.items for k in ['T1','T2','T3','T4','T5'])
    has_auth_titles = any(k in result.items for k in ['AT1','AT2','AT3','AT4','AT5'])

    if has_spread_titles:
        t_pass = sum(1 for k in ['T1','T2','T3','T4','T5'] if result.items.get(k))
        t_total = 5
    else:
        t_pass = 0
        t_total = 5

    if has_auth_titles:
        at_pass = sum(1 for k in ['AT1','AT2','AT3','AT4','AT5'] if result.items.get(k))
        at_total = 5
    else:
        at_pass = 0
        at_total = 5

    o_pass = sum(1 for k in ['O1','O2','O3','O4'] if result.items.get(k))
    has_O5 = 'O5' in result.items

    # 被看见力：标题部分取标题检测加权 + 开头部分
    title_weight = 0.6
    opening_weight = 0.4

    # 如果有两种标题检测（混合型），取最优
    if has_spread_titles and has_auth_titles:
        title_score = max(t_pass/t_total, at_pass/at_total)
    elif has_spread_titles:
        title_score = t_pass / t_total
    else:
        title_score = at_pass / at_total

    opening_score = o_pass / 4
    # O5存在则额外奖励
    if has_O5 and result.items.get('O5'):
        opening_score = min(opening_score + 0.1, 1.0)

    result.dimensions['被看见力'] = round((title_score * title_weight + opening_score * opening_weight) * 100, 1)

    # ② 被理解力 = S1-S4
    s_pass = sum(1 for k in ['S1','S2','S3','S4'] if result.items.get(k))
    result.dimensions['被理解力'] = round((s_pass/4) * 100, 1)

    # ③ 被记住力
    e_pass = sum(1 for k in ['E1','E2','E3','E4'] if result.items.get(k))
    remembered = e_pass/4 * 0.5
    remembered += 1.0 if result.items.get('I2') else 0
    remembered = remembered * 100
    result.dimensions['被记住力'] = round(min(remembered, 100), 1)

    # ④ 被传播力
    spread = 0
    spread += 0.25 if result.items.get('E3') else 0
    spread += 0.25 if result.items.get('E4') else 0
    spread += 0.20 if result.items.get('I1') else 0
    spread += 0.15 if result.items.get('I3') else 0
    spread += 0.15 if result.items.get('I4') else 0
    result.dimensions['被传播力'] = round(spread * 100, 1)

    # ⑤ 被资产化力
    asset = 0
    asset += 0.30 if result.items.get('T5') or result.items.get('AT4') else 0
    asset += 0.25 if result.items.get('I4') else 0
    asset += 0.25 if result.items.get('E1') else 0
    asset += 0.20 if result.items.get('E4') else 0
    result.dimensions['被资产化力'] = round(asset * 100, 1)


def diagnose(article: ArticleInput, article_type: str = ARTICLE_TYPE_SPREAD) -> DiagnosisResult:
    """执行21项检测，返回完整诊断结果。根据文章类型选择检测标准"""
    if article_type == ARTICLE_TYPE_AUTHORITY:
        return diagnose_authority(article)
    elif article_type == ARTICLE_TYPE_MIXED:
        return diagnose_mixed(article)
    else:
        return diagnose_spread(article)

    return result


# ============================================================================
# 诊断文本生成
# ============================================================================

def generate_diagnosis_text(result: DiagnosisResult, article_type: str = "spread") -> str:
    """基于诊断结果生成自然语言诊断"""
    dims = result.dimensions
    items = result.items

    # 找出最低维度
    lowest_dim = min(dims, key=dims.get)
    lowest_score = dims[lowest_dim]

    # 找出FAIL最多的维度类别
    cat_fails = {
        '标题': sum(1 for k in ['T1','T2','T3','T4','T5'] if not items.get(k)),
        '开头': sum(1 for k in ['O1','O2','O3','O4'] if not items.get(k)),
        '结构': sum(1 for k in ['S1','S2','S3','S4'] if not items.get(k)),
        '情感': sum(1 for k in ['E1','E2','E3','E4'] if not items.get(k)),
        '身份认同': sum(1 for k in ['I1','I2','I3','I4'] if not items.get(k)),
    }
    worst_cat = max(cat_fails, key=cat_fails.get)
    worst_fails = cat_fails[worst_cat]

    lines = []
    type_label = {"spread": "传播型", "authority": "权威型", "mixed": "混合型"}.get(article_type, "传播型")
    lines.append(f"📊 诊断结论：{result.source_label}")
    lines.append(f"📋 文章类型：{type_label}")

    # 综合评价
    if result.score >= 17:
        lines.append("状态：🟢 良好 — 内容资产质量较高，基本具备传播条件")
    elif result.score >= 12:
        lines.append("状态：🟡 需改 — 基础不差，但关键短板会拖累传播效果")
    else:
        lines.append("状态：🔴 薄弱 — 需要系统改造才能发挥内容资产价值")

    # 5维评分
    lines.append("")
    for dim_name in ['被看见力','被理解力','被记住力','被传播力','被资产化力']:
        score = dims.get(dim_name, 0)
        bar = "█" * int(score / 10) + "░" * (10 - int(score / 10))
        flag = "✅" if score >= 60 else ("⚠️" if score >= 30 else "❌")
        lines.append(f"  {flag} {dim_name}：{score:.0f}/100 {bar}")

    # 核心问题诊断
    lines.append("")
    lines.append(f"🔍 核心问题：{worst_cat}维度最薄弱（FAIL {worst_fails}/{5 if worst_cat in ['标题'] else 4}项）")
    lines.append(f"   最低维度：「{lowest_dim}」仅{lowest_score:.0f}分——这是最拖累传播效果的因素")

    # 改造建议
    lines.append("")
    lines.append("💡 改造建议：")

    if lowest_score < 40:
        lines.append(f"   · 优先级1：{lowest_dim}——这是内容资产价值最大瓶颈")
    if not items.get('T1'):
        lines.append("   · 标题缺少情感钩子（泪目/感动/真相/原来），改为情绪驱动标题")
    if not items.get('T2'):
        lines.append("   · 标题缺少数据冲击，加入具体数字增强可信度")
    if not items.get('O2'):
        lines.append("   · 开头没有人/对话/场景，建议用具体人物故事开场")
    if not items.get('E1'):
        lines.append("   · 全文缺少'小物见大'叙事，用一件具体的东西串起整个故事")
    if not items.get('I4'):
        lines.append("   · 末尾缺少参与邀请，加一句'你怎么看？留言区见'")

    return '\n'.join(lines)


def generate_improvement_suggestions(result: DiagnosisResult, article: ArticleInput) -> Dict[str, str]:
    """生成各维度的具体修改建议"""
    items = result.items
    suggestions = {}

    if not items.get('T1'):
        suggestions['标题-情感钩子'] = f"原标题「{article.title}」偏理性。尝试加入情感词：用「原来……」「泪目！……」「……的秘密」结构重写"
    if not items.get('T2'):
        suggestions['标题-数据冲击'] = "标题中增加至少一个≥3位的数字（年份/人数/距离/时长），如「800年前的……」「140万人……」"
    if not items.get('O1'):
        suggestions['开头-去说教感'] = "前100字去掉「随着/近年来/众所周知」等无效开头。建议直接以一个人/一个画面/一个问题起笔"
    if not items.get('O2'):
        suggestions['开头-人物化'] = "前三段没有具体人物或对话。请找一位跟主题相关的人物，用他的视角切入"
    if not items.get('E1'):
        suggestions['叙事-小物见大'] = "全文缺少具象锚点。找一件实物（一封家书/一张老照片/一块石碑/一件器物）贯穿叙事"
    if not items.get('I4'):
        suggestions['互动-参与邀请'] = "结尾增加号召性语句，如「你身边有这样的老物件吗？留言告诉我们」「转发给喜欢老杭州的朋友」"

    return suggestions


# ============================================================================
# 雷达图生成（可选，依赖matplotlib）
# ============================================================================

def render_radar(labels: List[str], values_1: List[float],
                 label_1: str = "",
                 values_2: Optional[List[float]] = None,
                 label_2: str = "",
                 filename: str = "radar.png") -> Optional[str]:
    """生成雷达图PNG，返回路径。需要matplotlib+numpy，否则返回None"""
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import numpy as np
    except ImportError:
        return None

    n = len(labels)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    fig.patch.set_facecolor('#1a1a2e')
    ax.set_facecolor('#1a1a2e')

    # 网格线
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20','40','60','80','100'], color='#888', size=9)
    ax.yaxis.grid(True, color='#333', alpha=0.5)
    ax.xaxis.grid(True, color='#333', alpha=0.5)

    # 第一组数据
    v1 = values_1 + values_1[:1]
    ax.plot(angles, v1, 'o-', linewidth=2, color='#00d4aa', label=label_1 or '当前')
    ax.fill(angles, v1, alpha=0.15, color='#00d4aa')

    # 第二组数据（对比模式）
    if values_2 is not None:
        v2 = values_2 + values_2[:1]
        ax.plot(angles, v2, 'o-', linewidth=2, color='#ff6b6b', label=label_2 or '优化后')
        ax.fill(angles, v2, alpha=0.10, color='#ff6b6b')

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, color='#ddd', size=11)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10,
              facecolor='#1a1a2e', edgecolor='#333', labelcolor='#ddd')

    plt.tight_layout()
    out_path = os.path.join(os.path.dirname(filename) or '.', 'radar.png')
    plt.savefig(out_path, dpi=120, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    return out_path


# ============================================================================
# HTML报告生成
# ============================================================================

def generate_html_report(result: DiagnosisResult, article: ArticleInput,
                         suggestions: Dict[str, str] = None,
                         compare_result: Optional[DiagnosisResult] = None,
                         compare_article: Optional[ArticleInput] = None,
                         article_type: str = "spread") -> str:
    """生成品牌化HTML诊断报告"""
    dims = result.dimensions
    items = result.items
    suggestions = suggestions or {}

    # 颜色编码
    def score_color(val):
        if val >= 60: return '#00d4aa'
        if val >= 30: return '#f0ad4e'
        return '#ff6b6b'

    def pass_emoji(passed):
        return '✅' if passed else '❌'

    # 5维评分条
    dims_html = ""
    for dim_name in ['被看见力','被理解力','被记住力','被传播力','被资产化力']:
        val = dims.get(dim_name, 0)
        color = score_color(val)
        dims_html += f"""
        <div class="dimension-row">
            <span class="dim-label">{dim_name}</span>
            <div class="dim-bar-bg">
                <div class="dim-bar" style="width:{val}%;background:{color}"></div>
            </div>
            <span class="dim-score" style="color:{color}">{val:.0f}</span>
        </div>"""

    # 21项明细
    detail_html = ""
    cat_order = [
        ("标题", ['T1','T2','T3','T4','T5']),
        ("开头", ['O1','O2','O3','O4']),
        ("结构", ['S1','S2','S3','S4']),
        ("情感", ['E1','E2','E3','E4']),
        ("身份认同", ['I1','I2','I3','I4']),
    ]
    name_map = {
        'T1':'情感钩子','T2':'数据冲击','T3':'身份标签','T4':'反差冲突','T5':'社交货币',
        'O1':'前三句钩子','O2':'具体的人','O3':'认知缺口','O4':'情绪锚点',
        'S1':'段落控制','S2':'去重检查','S3':'节奏变化','S4':'结尾留白',
        'E1':'小物见大','E2':'个人记忆','E3':'情感反转','E4':'社会认同',
        'I1':'地域骄傲','I2':'知识优越','I3':'社交货币','I4':'参与邀请',
    }
    desc_map = {
        'T1':'含情感触发词','T2':'含≥3位数字','T3':'含人群/地域标签','T4':'有反差结构','T5':'可代表身份转发',
        'O1':'无无效开头','O2':'有人物/对话','O3':'制造悬念','O4':'有情绪共鸣',
        'S4':'非“综上所述”收尾',
        'E1':'有“小物”锚点','E2':'触发个人记忆','E3':'有认知反转','E4':'含社会共识',
        'I1':'有地域/领域骄傲','I2':'有揭秘感','I3':'含“分享/推荐”','I4':'含参与邀请',
    }

    for cat_name, item_keys in cat_order:
        cat_passed = sum(1 for k in item_keys if items.get(k))
        cat_total = len(item_keys)
        detail_html += f"""
        <table class="detail-cat">
            <tr><td colspan="3" class="cat-header">{cat_name}（{cat_passed}/{cat_total}）</td></tr>"""
        for k in item_keys:
            passed = items.get(k, False)
            status_icon = pass_emoji(passed)
            bg = 'rgba(0,212,170,0.08)' if passed else 'rgba(255,107,107,0.08)'
            detail_html += f"""
            <tr style="background:{bg}">
                <td class="item-icon">{status_icon}</td>
                <td class="item-name">{name_map.get(k, k)}</td>
                <td class="item-desc">{desc_map.get(k, '')}</td>
            </tr>"""
        detail_html += "</table>"

    # 改造建议
    suggest_html = ""
    for key, val in sorted(suggestions.items()):
        suggest_html += f"<div class='suggest-item'>💡 <strong>{key}</strong>：{val}</div>"

    # 诊断文本
    diagnosis_text = generate_diagnosis_text(result, article_type)

    # 对比部分
    compare_html = ""
    if compare_result and compare_article:
        orig_dims = result.dimensions
        opt_dims = compare_result.dimensions
        compare_html = f"""
        <div class="section">
            <h2>📊 优化前后对比</h2>
            <p class="subtitle">看到改造如何提升内容资产价值</p>
            <table class="compare-table">
                <tr><th>维度</th><th>原稿</th><th>优化后</th><th>提升</th></tr>"""
        total_orig = 0
        total_opt = 0
        for dim in ['被看见力','被理解力','被记住力','被传播力','被资产化力']:
            o = orig_dims.get(dim, 0)
            p = opt_dims.get(dim, 0)
            diff = p - o
            arrow = "↑" if diff > 0 else ("↓" if diff < 0 else "→")
            color = "#00d4aa" if diff > 0 else ("#ff6b6b" if diff < 0 else "#888")
            total_orig += o
            total_opt += p
            compare_html += f"""
                <tr><td>{dim}</td><td>{o:.0f}</td><td>{p:.0f}</td><td style="color:{color}">{arrow} {diff:+.0f}</td></tr>"""
        avg_orig = total_orig / 5
        avg_opt = total_opt / 5
        avg_diff = avg_opt - avg_orig
        arrow = "↑" if avg_diff > 0 else ("↓" if avg_diff < 0 else "→")
        color = "#00d4aa" if avg_diff > 0 else ("#ff6b6b" if avg_diff < 0 else "#888")
        compare_html += f"""
                <tr class="total-row"><td><strong>综合</strong></td><td><strong>{avg_orig:.0f}</strong></td><td><strong>{avg_opt:.0f}</strong></td><td style="color:{color}"><strong>{arrow} {avg_diff:+.0f}</strong></td></tr>
            </table>
            <div class="upgrade-box">
                <span class="upgrade-icon">🚀</span>
                <span>核心提升：</span>
                <span id="upgrade-text">正在计算差异…</span>
            </div>
        </div>"""

        # 动态计算核心提升点
        diffs = {dim: opt_dims[dim] - orig_dims[dim] for dim in orig_dims if dim in opt_dims}
        sorted_diffs = sorted(diffs.items(), key=lambda x: -x[1])
        top_improvements = [f"{dim}(+{diff:.0f})" for dim, diff in sorted_diffs[:3] if diff > 0]
        if top_improvements:
            compare_html = compare_html.replace(
                '正在计算差异',
                '、'.join(top_improvements)
            )
        else:
            compare_html = compare_html.replace(
                "核心提升：</span>\n                <span id='upgrade-text'>正在计算差异…</span>",
                "核心提升：</span><span>差异不大，建议全面修改</span>"
            )

    # 综合评级
    if result.score >= 17:
        grade = "优质"
        grade_color = "#00d4aa"
    elif result.score >= 12:
        grade = "待优"
        grade_color = "#f0ad4e"
    else:
        grade = "薄弱"
        grade_color = "#ff6b6b"

    type_label = {"spread": "传播型", "authority": "权威型", "mixed": "混合型"}.get(article_type, "传播型")
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>白泽内容资产诊断报告 | {article.title}</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif; background: #0f0f1a; color: #e0e0e0; line-height: 1.7; }}
.report {{ max-width: 900px; margin: 0 auto; padding: 40px 20px; }}
.header {{ text-align: center; padding: 40px 0; border-bottom: 1px solid #2a2a3e; margin-bottom: 30px; }}
.header .logo {{ font-size: 14px; color: #00d4aa; letter-spacing: 3px; text-transform: uppercase; margin-bottom: 8px; }}
.header h1 {{ font-size: 28px; font-weight: 700; margin-bottom: 6px; }}
.header .sub {{ color: #888; font-size: 14px; }}
.header .grade {{ display: inline-block; margin-top: 16px; padding: 6px 24px; border-radius: 20px; background: {grade_color}20; color: {grade_color}; font-size: 18px; font-weight: 600; border: 1px solid {grade_color}40; }}
.meta {{ text-align: center; color: #666; font-size: 13px; margin-bottom: 30px; }}
.section {{ background: #1a1a2e; border-radius: 12px; padding: 28px; margin-bottom: 24px; border: 1px solid #2a2a3e; }}
.section h2 {{ font-size: 20px; margin-bottom: 4px; color: #fff; }}
.section .subtitle {{ color: #888; font-size: 13px; margin-bottom: 20px; }}
.dimension-row {{ display: flex; align-items: center; margin-bottom: 14px; }}
.dim-label {{ width: 90px; font-size: 14px; flex-shrink: 0; }}
.dim-bar-bg {{ flex: 1; height: 20px; background: #2a2a3e; border-radius: 10px; overflow: hidden; margin: 0 14px; }}
.dim-bar {{ height: 100%; border-radius: 10px; transition: width 0.8s ease; }}
.dim-score {{ width: 40px; text-align: right; font-weight: 600; font-size: 15px; }}
.detail-cat {{ width: 100%; border-collapse: collapse; margin-bottom: 12px; }}
.cat-header {{ font-weight: 600; padding: 10px 0 6px; color: #aaa; font-size: 13px; border-bottom: 1px solid #2a2a3e; text-transform: uppercase; letter-spacing: 1px; }}
.detail-cat td {{ padding: 6px 0; border-bottom: 1px solid #1f1f32; }}
.item-icon {{ width: 28px; text-align: center; }}
.item-name {{ width: 100px; font-weight: 500; }}
.item-desc {{ color: #888; font-size: 13px; }}
.diagnosis-box {{ background: #0f0f1a; border-left: 3px solid {grade_color}; padding: 16px 20px; border-radius: 0 8px 8px 0; margin-top: 12px; white-space: pre-wrap; font-size: 14px; line-height: 1.8; color: #ccc; }}
.suggest-item {{ padding: 10px 14px; margin-bottom: 8px; background: #0f0f1a; border-radius: 8px; font-size: 14px; }}
.compare-table {{ width: 100%; border-collapse: collapse; margin: 16px 0; }}
.compare-table th {{ text-align: left; padding: 10px 12px; background: #0f0f1a; color: #888; font-size: 13px; border-bottom: 1px solid #2a2a3e; }}
.compare-table td {{ padding: 10px 12px; border-bottom: 1px solid #1f1f32; }}
.total-row {{ background: #0f0f1a; }}
.upgrade-box {{ margin-top: 16px; padding: 14px 18px; background: linear-gradient(135deg, #00d4aa10, #00d4aa05); border: 1px solid #00d4aa30; border-radius: 8px; font-size: 15px; display: flex; align-items: center; gap: 8px; }}
.upgrade-icon {{ font-size: 22px; }}
.footer {{ text-align: center; padding: 30px 0; color: #555; font-size: 13px; border-top: 1px solid #2a2a3e; margin-top: 30px; }}
.footer strong {{ color: #00d4aa; }}
@media (max-width: 600px) {{ .report {{ padding: 20px 12px; }} .section {{ padding: 18px; }} .dim-label {{ width: 70px; font-size: 13px; }} }}
</style>
</head>
<body>
<div class="report">
    <div class="header">
        <div class="logo">白泽造物 · 内容资产诊断系统</div>
        <h1>内容资产诊断报告</h1>
        <div class="sub">{article.title}</div>
        <div class="grade">{grade}</div>
    </div>
    <div class="meta">诊断日期：{datetime.now().strftime('%Y-%m-%d %H:%M')} &nbsp;|&nbsp; 文章类型：{type_label} &nbsp;|&nbsp; 底层评分：{result.score}/21 &nbsp;|&nbsp; 分析维度：5大前台 · 21项底层</div>

    <div class="section radar-section">
        <h2>📡 五维雷达</h2>
        <p class="subtitle">被看见 → 被理解 → 被记住 → 被传播 → 被资产化</p>
        {dims_html}
    </div>

    <div class="section">
        <h2>🔍 诊断详情</h2>
        <p class="subtitle">21项底层检测逐项分析</p>
        {detail_html}
        <div class="diagnosis-box">{diagnosis_text}</div>
    </div>

    <div class="section">
        <h2>💡 改造建议</h2>
        <p class="subtitle">基于诊断的定向优化方案</p>
        {suggest_html if suggest_html else '<div style="color:#888;font-size:14px;">暂无具体改造建议，基础检测项均表现良好。</div>'}
    </div>

    {compare_html}

    <div class="footer">
        <p>本报告由 <strong>白泽造物（杭州）数字文化有限公司</strong> 内容资产诊断系统 V1.1 生成</p>
        <p style="margin-top:4px;">基于21项指标的在地文化内容传播与资产化评估模型</p>
    </div>
</div>
</body>
</html>"""
    return html


# ============================================================================
# 输出模式
# ============================================================================

def mode_stress(article: ArticleInput, article_type: str = ARTICLE_TYPE_SPREAD) -> str:
    """模式A：内部质检——简洁文本输出"""
    result = diagnose(article, article_type)
    diagnosis = generate_diagnosis_text(result, article_type)
    return diagnosis


def mode_report(article: ArticleInput, output: Optional[str] = None,
                article_type: str = ARTICLE_TYPE_SPREAD) -> str:
    """模式B：报告输出——品牌化HTML"""
    result = diagnose(article, article_type)
    suggestions = generate_improvement_suggestions(result, article)
    html = generate_html_report(result, article, suggestions, article_type=article_type)

    # 尝试生成雷达图
    dims = result.dimensions
    labels = list(dims.keys())
    values = [dims[k] for k in labels]
    radar_path = render_radar(labels, values, filename=output or "report.html")

    out_path = output or f"白泽诊断报告_{article.title[:20]}.html"
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    msg = f"✅ 报告已生成：{os.path.abspath(out_path)}"
    if radar_path and os.path.exists(radar_path):
        msg += f"\n📡 雷达图已保存：{os.path.abspath(radar_path)}"
    return msg


def mode_compare(path1: str, path2: str, output: Optional[str] = None,
                 article_type: str = ARTICLE_TYPE_SPREAD) -> str:
    """模式C：对比——原稿 vs 优化稿"""
    orig = ArticleInput.from_file(path1, label="原稿")
    opt = ArticleInput.from_file(path2, label="优化稿")

    result_orig = diagnose(orig, article_type)
    result_opt = diagnose(opt, article_type)

    # 生成优化建议（从原稿角度）
    suggestions = generate_improvement_suggestions(result_orig, orig)

    html = generate_html_report(result_orig, orig, suggestions,
                                 compare_result=result_opt, compare_article=opt,
                                 article_type=article_type)

    out_path = output or f"白泽对比报告_{orig.title[:20]}.html"
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)

    # 控制台摘要
    lines = []
    lines.append(f"📊 对比分析：{orig.title}")
    lines.append(f"  {'维度':<10} {'原稿':>6} {'优化':>6} {'提升':>6}")
    o_dims = result_orig.dimensions
    p_dims = result_opt.dimensions
    for dim in o_dims:
        o = o_dims.get(dim, 0)
        p = p_dims.get(dim, 0)
        diff = p - o
        arrow = "↑" if diff > 0 else ("↓" if diff < 0 else "→")
        lines.append(f"  {dim:<8} {o:>5.0f}  {p:>5.0f}  {arrow} {diff:>+4.0f}")
    avg_o = sum(o_dims.values()) / len(o_dims)
    avg_p = sum(p_dims.values()) / len(p_dims)
    lines.append(f"  {'─'*32}")
    lines.append(f"  综合均分: {avg_o:.0f} → {avg_p:.0f} (提升 {avg_p-avg_o:+.0f})")
    lines.append(f"✅ 对比报告已生成：{os.path.abspath(out_path)}")
    return '\n'.join(lines)


# ============================================================================
# CLI入口
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="白泽内容资产诊断系统 V1.2",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
模式说明:
  stress  ── 内部质检模式    快速文本评分（适合AI写稿后自动检测）
  report  ── 报告输出模式    品牌化HTML报告（对外交付用）【默认】
  compare ── 对比模式        原稿vs优化稿，评分跃升可视化

文章类型:
  spread   ── 传播型【默认】  检测情感钩子/数据冲击/反差结构
  authority ── 权威型         检测现场入口/判断感/发现过程
  mixed    ── 混合型         现场入口 + 适度钩子

示例:
  python stress_test.py article.md
  python stress_test.py --type authority article.md
  python stress_test.py --mode stress --type spread article.md
  python stress_test.py --mode report --type authority article.md -o report.html
  python stress_test.py --mode compare orig.md opt.md -o compare.html
        """
    )
    parser.add_argument('files', nargs='+', help='文章文件路径')
    parser.add_argument('--mode', '-m', choices=['stress', 'report', 'compare'],
                        default='report', help='运行模式（默认: report）')
    parser.add_argument('--type', '-t', choices=['spread', 'authority', 'mixed'],
                        default='spread', help='文章类型（默认: spread，对客户交付用）')
    parser.add_argument('--output', '-o', help='输出文件路径（report/compare模式）')

    args = parser.parse_args()

    # Pass article_type through all mode functions
    article_type = args.type

    if args.mode == 'compare':
        if len(args.files) < 2:
            print("❌ 对比模式需要两个文件: orig.md opt.md")
            sys.exit(1)
        result = mode_compare(args.files[0], args.files[1], args.output, article_type)
    elif args.mode == 'report':
        for fpath in args.files:
            article = ArticleInput.from_file(fpath)
            result = mode_report(article, args.output, article_type)
    else:  # stress
        for fpath in args.files:
            article = ArticleInput.from_file(fpath)
            result = mode_stress(article, article_type)

    print(result)


if __name__ == '__main__':
    main()
