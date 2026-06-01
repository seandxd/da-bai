---
name: baize-wechat-publisher
description: 白泽品牌引擎（Markdown→品牌HTML渲染）+ 小琢排版工作流参考。写稿转MD→飞书发给小琢→小琢排版存草稿。品牌引擎用于预览/提案/小绿书/网站。品牌渲染引擎四支柱：BCP8标签协议、品牌色系、AST解析器、WechatRenderer。
trigger: 用户说"发一篇文章"、"发布"、"推送"、"写稿"、"品牌排版"、"品牌引擎"、"BCP标签"、"小琢排版"、"存草稿"、"文档"、"备份资产"、"数据安全"时加载。<br>注意：大白只写MD稿件→发给小琢排版。不操作微信编辑器。涉及"存草稿箱"、"发布"、"保存草稿"时不要自己操作，走小琢流程。
version: 2.1.0
author: Baize-ZaoWu / XiaoZhuo
license: MIT
metadata:
  hermes:
    tags: [baize, weixin, publish]
    category: baize
    priority: high
    related_skills: [ui-ux-pro-max, brand-website-system]
---

# 白泽造物 · 品牌渲染引擎 + 微信排版工作流

> **核心职责**：白泽品牌引擎（Markdown+BCP 8标签 → 品牌HTML）+ 小琢排版工作流。\n> **当前工作流（2026-05-22 谷主确认，2026-05-26再次验证）**：\n> \n> 🥇 **主路径（首选）：大白写MD稿件 → AST/Brand验证 → 飞书发给小琢 → 小琢排版存草稿箱 → 谷主发布**\n> 🥈 **备选路径（用户明确要求自动化时尝试）：`cli.py publish --no-publish` → 但必须告知用户可能看不到Chrome窗口 → 失败立刻转主路径**\n> \n> 大白**不操作微信编辑器**。不创建草稿、不填正文、不点保存。品牌引擎的输出（品牌HTML）用于预览/提案/小绿书排版参考，**不直接喂给微信编辑器**。\n> \n> **绝不点发布**按钮——永久红线。

---

## 一、核心工作流（2026-05-22 谷主确认，2026-05-26更新）\n\n> **教训**：大白花了一整天写Playwright自动化填草稿箱的脚本，结果每次都有问题（内容贴标题、字体太大、存成代码）。用户说「你不行呀」后改了策略——**小琢手动排20分钟 = 大白自动排2小时还出错**。不用技术手段解决本应该用人的判断力解决的问题。\n>\n> **2026-05-26 新教训**：自动化存草稿（`cli.py publish --no-publish`）在非交互终端中 Chrome 窗口不可见，用户扫码失败。详见 `references/automated-publish-pitfalls.md`。\n\n### 决策树：用户要求"发到公众号"时\n\n```\n用户说"帮我发到公众号" / "排版后上传"\n  │\n  ├─→ 先问走自动化路径还是小琢路径\n  │\n  ├→ 🥇 小琢路径（首选/默认）\n  │   发MD文件+封面图+标题/摘要给谷主 → 谷主转小琢\n  │   证据：小琢手动排20分钟=大白自动排2小时还出错\n  │\n  └→ 🥈 自动化路径（仅当用户明确要求时）\n       ① cli.py status 检查（仅供参考，不可靠）\n       ② 告知用户"Chrome会打开，但你可能在桌面看不到弹窗"\n       ③ 在 foreground terminal 运行 cli.py publish --no-publish\n       ④ 如果用户说看不到Chrome → 立即转小琢路径\n       ⑤ 如果扫码成功 → 通知谷主去草稿箱预览\n```\n\n### 标准流程

```
① 写稿
   用BCP 8标签编排Markdown文章
        ↓
② AST解析验证
   python -c "from src.brand.ast import parse_markdown; d=parse_markdown(open('文章.md').read()); print(f'✅ {len(d.children)}个节点'); [print(f'  [{c.tag or \"无标签\"}] {c.text[:30]}...') for c in d.children]"
        ↓
③ 品牌渲染验证（可选，确认视觉效果）
   python -c "from src.brand.baize import markdown_to_wechat_with_brand; print(markdown_to_wechat_with_brand(open('文章.md').read(), True, '标题'))"
        ↓
④ MD文件 → 飞书发给小琢
   send_message(message=f'MEDIA:{path}', target='feishu:ou_c17598263c0253911e9685fdfd0e8d35')
        ↓
⑤ 小琢在微信编辑器排版 → 存草稿箱（大白不动编辑器）
        ↓
⑥ 谷主预览 → 手动群发
```

**大白不碰微信编辑器。不登录公众号后台。不填草稿。**

---

## 二、BCP 8标签协议（白泽内容协议 v1.0.0）

三层分离架构：协议层(protocol.py) → 解析层(ast.py) → 渲染层(baize.py)，任一平台换渲染器不影响协议和解析。

### 8个品牌组件（2026-05-22 视觉层次重设计）

> ⚠️ **2026-05-22 重大更新**：大白用 `ui-ux-pro-max`（67种UI风格+161调色板+99条UX指南）重新设计了8个组件的视觉权重。核心原则：**按功能分量分配视觉分量**——断言该重，提醒该轻，案例该扎实。
>
> 以下样式为品牌引擎 `baize.py` 的实际输出。粘贴到微信编辑器后ProseMirror可能调整部分样式，小小琢的手工微调不在代码覆盖范围内。

| 标签 | 组件名 | 设计理念 | 实际渲染效果 | 可嵌套 |
|:----|:------|:---------|:-----------|:------:|
| `[开篇]` | scene | **轻盈入场**——低分量，不加硬边框，像推开门走进一个空间 | 浅陶底(#F8F3EE)圆角卡6px，padding 24px，15px深灰(#3C3C3C)正文，行距1.85 | ❌ |
| `[判断]` | judgment | **有分量的断言**——高分量，深色底迫使人停下来读 | **深棕底(#8B5E3C)**+白色16px加粗大字+金色小标「▼ 白泽判断」11px，letter-spacing 2px | ❌ |
| `[金句]` | quote | **可传播的引语**——中高分量，大量留白+装饰线，自带截屏转发属性 | 居中17px赭石(#8B5E3C)，**上下金色(#C9A96E)细线装饰**，padding 28px | ❌ |
| `[案例]` | case | **可信的佐证**——中分量，灰白底传达客观感，棕底标题栏像微型case study | **白底+1px极浅陶(#E8DDD2)边框+overflow:hidden**，**棕底(#8B5E3C)白字标题栏**「◆ 案例」13px，正文padding 16px | ✅ |
| `[方法]` | method | **可操作的指引**——中分量，暖底亲和，金标暗示"有价值的方法论" | 暖米白底(#FDF8F3)圆角卡6px，**金色标签**「✦ 方法」12px bold，正文15px | ✅ |
| `[提醒]` | warning | **温和的界限**——低中分量，最克制的一档，不制造焦虑 | **浅灰底(#F8F3EE)**+**棕字(#8B5E3C)**「⚠ 边界提醒」12px，正文14px中灰(#666666) | ❌ |
| `[白泽观点]` | insight | **有重量的定调**——高分量，全篇最有品牌感的位置，深棕底像书的末章 | **深棕底(#8B5E3C)**+白色16px粗体，底接**30px金色分隔线**+**金色(#C9A96E)「白泽造物」**收束 | ❌ |
| `[关注]` | cta | **温和的邀请**——中高分量，渐变底，叫卖感降到最低 | 渐变底(#8B5E3C→#3C5A3C)圆角8px，白色16px标题，**金色小字「让在地文化长出新故事」** | ❌ |

> ⚠️ **注意**：以上是品牌引擎 `baize.py` 输出样式。粘贴到微信编辑器后，**ProseMirror 可能调整部分样式**。小小琢在编辑器里的手工微调不在代码覆盖范围内。如果系统输出需要跟小琢手工版本一致，需把微调反哺回 `baize.py`。

### 品牌色值表（11色）

| 变量名 | 色值 | 用途 | 色块 |
|:-------|:-----|:-----|:----:|
| `primary` | **#8B5E3C** | 主色——品牌基调，标题/标签/左竖线 | 🟤 |
| `secondary` | **#3C5A3C** | 辅色——自然生长，内容高亮/案例边框 | 🟢 |
| `accent` | **#C9A96E** | 点缀——价值光泽，方法标签/提醒边框 | ✨ |
| `bg_warm` | **#FDF8F3** | 卡片背景（判断/方法） | 🧈 |
| `bg_light` | **#F8F3EE** | 卡片/引用背景（开篇/提醒） | 🥛 |
| `bg_green` | **#FAFBF8** | 案例背景 | 🌿 |
| `bg_golden` | **#FFFCF5** | 提醒背景 | 🌾 |
| `text_main` | **#3C3C3C** | 正文深灰 | ⬛ |
| `text_light` | **#999999** | 辅助信息浅灰 |  |
| `text_label` | **#666666** | 引用正文 中灰 |  |
| `border` | **#E8DDD2** | 分隔线/边框/极浅陶 |  |

> 所有色值集中定义于 `src/brand/protocol.py` 的 `COLORS` 字典。调整品牌色只需改这一处。不要用微信编辑器手动改色。

### 标准Markdown渲染（无标签时）

| 元素 | 渲染效果 |
|:----|:--------|
| 标题 h1 | 居中赭石色 |
| 标题 h2 | 左4px赭石竖线 + 暖米色背景 |
| 标题 h3 | 赭石色下划线 |
| 引用 > | 左4px赭石竖线 + 浅陶色(#F8F3EE)背景 |
| `**粗体**` | 深绿色 |
| `*斜体*` | 赭石色 |
| `[链接]()` | 赭石色 + 金色下划线 |
| `` `代码` `` | 浅陶色背景 |
| `~~删除~~` | 浅灰色 |
| 分割线 | 极浅陶色 |

---

## 三、命令速查

```bash
cd ~/publishing-system
VENV=/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python

# 登录（首次，谷主扫码）
$VENV cli.py login

# 检查登录状态
$VENV cli.py status

# 存草稿（标准操作）
$VENV cli.py publish \
  --title "文章标题（≤64字）" \
  --content-file 文章.md \
  --cover "封面图路径.jpg" \
  --no-publish

# 一篇测试文章看品牌渲染效果
$VENV cli.py publish \
  --title "在地文化，重新被看见" \
  --content-file demo/test-article.md \
  --no-publish
```

---

## 四、安全守则（红线 — 永久有效）

| 动作 | 能做吗 | 说明 |
|:----|:------|:-----|
| ✅ 写稿+BCP排版+品牌渲染 | 全权负责 | 品牌引擎自动完成 |
| ✅ 发送MD+封面给谷主/小琢 | 全权负责 | 主路径（首选） |
| ⚠️ 自动化存草稿（`cli.py publish --no-publish`） | **备选路径，仅当用户明确要求** | Chrome窗口在非交互终端可能不可见。失败立刻转小琢。详见 `references/automated-publish-pitfalls.md` |
| ✅ 上传封面图 | 备选路径时全权负责 | Playwright set_input_files |
| ❌ **点"发布/群发"按钮** | **绝不碰，留给谷主** | 永久红线 |
| ❌ 删除草稿 | 先问谷主 | 草稿删除不可逆 |
| ❌ 改品牌色值/组件样式 | 需改 baize.py 源码 | 不能临时用微信编辑器手动改色 |
| ❌ **跨账号操作** | **绝不混用 session** | 见「多账号隔离」章节 |

### 多账号隔离

系统管理3个独立微信公众平台账号，各有独立session和草稿箱：

| Profile | 公众号 | session目录 | 用途 |
|:--------|:-------|:-----------|:-----|
| `baizaozhaowu` | 白泽造物 | `sessions/baizaozhaowu/` | 主阵地 |
| `rongjianai` | 融见AI | `sessions/rongjianai/` | 冷锐数据风 |
| `zhihu` | 知乎 | `sessions/zhihu/` | 同步 |

**铁律**：登录A账号时不能用B账号的session写草稿。窜账号后文章会跑到别人的草稿箱，发出去显示的是别人的公众号名。操作时用 `--profile` 参数指定。

### 保存按钮：5层递进定位策略

微信后台更新过三次编辑器，保存按钮选择器每次都在变：

```javascript
// 第1层：Role定位（最可靠）
page.get_by_role('button', name='保存为草稿')
// 第2层：文本精准匹配
page.locator('a, button, span').filter(has_text='保存为草稿')
// 第3层：CSS类名
'.js_btn_save, a.btn_save, [data-action="save"]'
// 第4层：XPath
"//*[text()='保存为草稿']"
// 第5层：JS兜底（当前draft.py使用）
document.querySelectorAll('a, button, span').forEach(el => {
    if (el.textContent.trim() === '保存为草稿') el.click();
});
```

---

## 五、首次使用

1. **浏览器就绪**：使用系统 Chrome（`channel='chrome'`），无需下载 Playwright Chromium
2. **首次登录**：跑 `cli.py login` → 弹出 Chrome → 谷主微信扫码 → session 自动持久化到 `sessions/browser-profile/`
3. **后续使用**：不需要再扫码，直接 `cli.py publish --no-publish` 存草稿

---

## 六、品牌引擎核心文件

```
src/brand/
 ├── protocol.py  (272行) — BCP协议常量 + AST数据结构（纯语义层）
 ├── ast.py       (356行) — Markdown解析器 → 白泽语义树(ContentNode)
 └── baize.py     (483行) — 品牌排版渲染器 → 微信HTML
```

**关键设计决策**：

| 决策 | 理由 |
|:----|:-----|
| 三层分离（协议/解析/渲染） | 任一平台换渲染器不影响协议和解析 |
| 纯语义层不依赖渲染实现 | 未来可支持小红书/抖音/知乎等平台 |
| 可嵌套标签（案例/方法） | 支持复杂内容结构 |
| 标签按长度降序匹配 | 避免 `[白泽观点]` 被 `[白泽]` 误匹配 |
| 品牌色全部集中定义 | 改色只需改COLORS字典 |
| 内联Markdown转品牌色 | 保持写稿体验（`**粗体**`），输出自动品牌化 |

---

## 品牌引擎 vs 小琢排版策略

### ⚠️ 核心教训：写文档前必须先读源码

> **教训来源**：2026-05-22 大白凭记忆写README文档，8个BCP组件样式写错了4个（判断写成"金边"实际是深棕底、案例写成"绿边"实际是白底棕标题栏、提醒写成"黄框"实际是浅灰底、观点写成"双线"实际是深棕底+金标）。小琢逐条对照代码后指出4处硬伤。
>
> **规则**：涉及系统文档（README、SKILL.md中的技术描述、组件样式说明），必须先 `cat` 或 `read_file` 读取源码确认后再写。不凭印象下笔。

### 设计工作前必须加载 ui-ux-pro-max

> 教训：大白写品牌引擎时凭直觉做CSS，没调用 `ui-ux-pro-max` skill。结果8个组件样式千篇一律，被小琢指出4处设计错误。
>
> **规则**：涉及品牌引擎的视觉样式调整、新组件设计、配色方案时，必须先加载 `ui-ux-pro-max`。它有67种UI风格、161个调色板、99条UX指南。不做凭感觉设计。

设计系统详情见 `references/bcp-design-system.md`。

### 何时用哪个

| 场景 | 用品牌引擎 | 用小琢排版 |
|:----|:----------|:----------|
| 全新写稿，无现成模板 | ✅ 自动生成BCP品牌渲染 | ❌ |
| 用户说"用小琢排版"、"品牌格式不对" | ❌ | ✅ 从已有草稿提取样式 |
| 已有排版好的历史草稿 | ❌ | ✅ 扒HTML直接复用 |

**小琢排版提取流程**：
1. 导航到草稿箱列表 → 找到有小琢排版的文章 → 打开编辑
2. 用 `page.evaluate` 提取编辑器 #1 的 `innerHTML`
3. 保存到 `references/xiaozhuo-template.html` 作为后续模板
4. 以后写新稿时：用新内容**替换**模板中的正文文本（保持样式结构不变）

详见 `references/xiaozhuo-brand-extraction.md`。

```python
# 提取已有草稿的品牌HTML
styles = page.evaluate("""
    () => {
        const eds = document.querySelectorAll('.ProseMirror');
        const e = eds[1];
        return e ? e.innerHTML : '';
    }
""")
with open('references/xiaozhuo-template.html', 'w', encoding='utf-8') as f:
    f.write(styles)
```

### 品牌引擎字号规范（重要）

ProseMirror 粘贴 HTML 时可能不保留 inline `font-size`，导致显示异常。

| 建议 | 说明 |
|:----|:-----|
| ✅ **不带 inline font-size** | 让微信编辑器用默认字号。ProseMirror 的 paste 处理器可能忽略行内字号 |
| ✅ **用语义标签替代字号** | 用 `<h1>`~`<h6>`、`<strong>`、`<em>` 等，不写 `style="font-size:..."` |
| ✅ **颜色 + 背景 + 边框 OK** | 这些在粘贴时通常保留。只放弃 font-size |
| ❌ 不要写 `font-size:15px` | 除非已验证在目标微信公众号编辑器中正常显示 |
| ❌ 不要用 `18px` 以上字号 | 用户反馈"字体太大了" |

如果必须控制字号，优先用微信编辑器自带的工具栏调整（用户手动），而不是内联样式。

## 七、资产保护与备份

> 2026-05-22 上线。核心资产全部在C盘一块SSD上，零备份是最大风险。

### 备份体系

| 保护层 | 频率 | 位置 |
|:------|:----|:-----|
| 🏠 D盘本地tar | 每日凌晨3点 | `D:\hermes-backup\baize-daily.tar.gz` |
| ☁️ GitHub私有仓库 | 每日凌晨3点推送 | `github.com/seandxd/baize-assets`（私有） |
| 💻 本地git提交 | 持续 | `~/.hermes-backup-tmp/`（已推送） |

### 备份内容

包含21个白泽技能（品牌/内容/写作/设计/审稿/发布等）共计248个文件、32,235行代码，记忆文件（MEMORY.md + USER.md）、Hermes配置（config.yaml）、发布系统（品牌引擎+CLI）、知识库（wiki/archive/记忆树）。

### 恢复方式

```bash
# 从GitHub克隆
git clone https://github.com/seandxd/baize-assets.git
# 从D盘恢复
tar -xzf /d/hermes-backup/baize-YYYYMMDD.tar.gz -C ~/
# 知识库
cp -r /d/hermes-backup/knowledge-YYYYMMDD/ /d/hermes-memory/
```

### 注意：网络限制

这台Windows机器直连GitHub经常超时。git push必须通过代理：
```bash
git -c http.proxy=http://127.0.0.1:7897 push
```
如果网络不通，备份暂停到D盘，等网络恢复后再推。认证凭据保存在 `~/.git-credentials`。

---

## 八、文档编写规则（2026-05-22 小琢评审后定）

> **教训来源**：大白凭记忆写README，8个BCP组件样式写错了4个。小琢逐条对照 `baize.py` 源码后指出4处硬伤、5处遗漏。

### 写文档前先读源码

涉及系统文档（README、SKILL.md中的技术描述、组件样式说明），必须先 `cat` 或 `skill_view` 读取源码确认后再写。**不凭印象下笔。**

### 写完后自检清单

- [ ] 每个技术细节是否从源码确认过，而非凭记忆写的
- [ ] BCP标签样式是否跟 `baize.py` 的 `COMPONENT_TEMPLATES` 逐条对齐
- [ ] 分类体系是否一致（不要混「已修复/未修复/需注意」三种标签）
- [ ] 专有名词是否中性化（不要用只有内部人懂的昵称）
- [ ] 安全红线是否显式写出（不要当常识省略）
- [ ] 关键数据（色值/API地址/路径）是否跟源码一致

### 设计工作前先加载 ui-ux-pro-max

涉及品牌引擎的视觉样式调整、新组件设计、配色方案时，必须先加载 `ui-ux-pro-max` skill。它有67种UI风格、161个调色板、99条UX指南。**不做凭感觉设计。**

---

## 九、用户工作流偏好（重要）

> 用户原话：
> - 「小琢没那么反反复复的」「大白你真有点笨哦」
> - 「你是已经开了个页面，又开一个空页面」
> - 「没看见写字呀」
> - 「等你输入」
>
> 核心期望：**一次到位，不反复开关。不要开多余的窗口，不要关正在用的窗口。**

| 原则 | 说明 |
|:----|:-----|
| **不反复登录** | 登录一次后，后续操作在同一 session 内完成。不要关了浏览器再重开 |
| **不关浏览器** | 登录后、填内容后、保存后，浏览器一直开着。除非用户明确说「关掉」 |
| **不要多开窗口** | 如果用户已经有一个浏览器窗口打开着编辑器，不要另开一个。先关掉所有 Chrome 再开新的，或连已有窗口（`connect_over_cdp`） |
| **一步到位** | 宁愿一次脚本跑久一点，也不要分步操作反复打断用户。完整管线写在同一个脚本里：登录→跳转→渲染→填内容→保存→保持打开 |
| **先验证再提交** | 用 Python 验证管线结果（品牌渲染等），确认无误再打开浏览器操作。不要在浏览器里调试，先在本机验证再一次性执行 |
| **后台进程的可见性** | 背景进程的 stdout 在进程退出前可能不可见。使用 `flush=True` + 写日志文件双保险，让用户能通过 log.txt 看到进度 |

脚本设计原则：
```python
# ❌ 不要：分步操作，每步关一次浏览器
python cli.py login   # 用户扫码 → 关
python cli.py publish  # 再开 → 又关

# ✅ 要：一个脚本跑到底，浏览器全程开着
# 登录→跳转编辑页→填标题→填正文→保存→while True 保持打开

# ❌ 不要：开新窗口时没关旧的
# 导致用户同时看到两个Chrome窗口，一个有效一个空白

# ✅ 要：先杀Chrome再开新会话
subprocess.run(['powershell', '-Command', 'Stop-Process -Name chrome -Force -ErrorAction SilentlyContinue'])
```

## 十、已知问题与陷阱

### ⚠️ Token 参数：直接跳草稿页会报"请重新登录"

新建图文页 URL 需要 `token=xxx` 参数，该参数必须从首页 `/cgi-bin/home` URL 中提取。

```python
# ✅ draft.py create_draft 中已实现
token_match = re.search(r'token=(\\d+)', page.url)
token = token_match.group(1) if token_match else ""
draft_url = f"https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit&action=edit&type=10&isMul=0&isNew=1&token={token}"
```

**重要**：首页 URL 中的 `token` 值在页面显示会被隐藏为 `***`，但 `page.url` 获取的是浏览器实际 URL（含真实 token），`re.search` 能正确提取。

### ⚠️ Playwright evaluate 传参安全

**永远用 `arg` 参数传值，不要拼接到 JS 字符串中**，否则商品名称、HTML 标题等含特殊字符（`'`, `` ` ``, `${}`）时会报 JS 语法错误。

```python
# ✅ 正确
page.evaluate("""([sel, val]) => document.querySelector(sel).value = val""",
    [SELECTORS["title_input"], title])

# ❌ 错误：标题含「」或特殊字符时 SyntaxError
page.evaluate(f"document.querySelector('#title').value = '{title}'")
```

详见：
- `references/wechat-mp-auth-and-editor.md`
- `references/prosemirror-content-insertion.md` — ProseMirror 内容插入方案 + 编辑器 #0/#1 区分 + 标题污染检测

### ⚠️ ProseMirror 编辑器内容插入（核心难点）

微信公众平台 2026 年版编辑器的正文区域是 **ProseMirror** 架构（非 UEditor）。

页面中有两个 `.ProseMirror` 元素：
| 索引 | 用途 | 特点 |
|:---|:-----|:-----|
| `#0` | 摘要/预览面板 | 内容为 0-38 字符的占位符。**动它会污染标题框！** |
| `#1` (`.ProseMirror-focused`) | **正文编辑器** | 需要填写内容的目标。初始含 8-300 字符的模板内容 |

**正确的插入方式**：使用 ClipboardEvent 模拟粘贴，只操作编辑器 #1。

**字体处理策略**：
- 品牌引擎生成的 HTML 含 `font-size:15px` 等内联字号 → ProseMirror 粘贴后可能显示异常（字体太大或太小）
- **推荐：先试不带 font-size 的纯语义 HTML**，让微信用默认字号
- 如果品牌渲染必须带字号 → 粘贴后让用户预览，字号异常则回退到纯语义版本

```python
# 两种版本准备，先试无字号版本
html_no_fontsize = html_content.replace(r'font-size:\d+px;', '')
# 如果无字号版本显示正常 → 用这个
# 如果用户要求精确字号 → 用带字号的版本
```

```javascript
// ✅ 正确：只粘贴到编辑器 #1（正文编辑器）
const editors = document.querySelectorAll('.ProseMirror');
const editor = editors[1];  // 只操作第二个！
editor.focus();
editor.innerHTML = '';

const dt = new DataTransfer();
dt.setData('text/html', htmlContent);      // 给 ProseMirror 解析 HTML
dt.setData('text/plain', plainTextVersion); // 备选纯文本
editor.dispatchEvent(new ClipboardEvent('paste', {
    clipboardData: dt, bubbles: true, cancelable: true
}));
```

**不要做的事：**
```javascript
// ❌ innerHTML 直接赋值 → 保存时变成纯文本源码
editor.innerHTML = html;

// ❌ 粘贴到所有编辑器 → 编辑器 #0 内容同步到标题框
editors.forEach(e => doPaste(e, html));

// ❌ 使用 inline font-size → 字体覆盖微信默认，可能显示异常
<p style="font-size:15px">...</p>  // → 改用无样式的 <p>...</p>
```

**兜底方案**（如果 ClipboardEvent 因安全策略失效）：
```javascript
document.execCommand('insertHTML', false, html);
```
但 `execCommand` 已废弃，部分浏览器不支持。

**draft.py 中的 `_fill_body` 方法已使用 ClipboardEvent 方案**。

### ⚠️ 编辑器选择器（2026年确认）

已确认的可用选择器：

| 区域 | 选择器 | 状态 |
|:----|:------|:----:|
| 标题 | `textarea#title` | ✅ 可用，用 JS `value + dispatchEvent('input')` |
| 作者 | `input#author` | ✅ 可用 |
| 正文编辑器 | `.ProseMirror.ProseMirror-focused`（第2个，索引1） | ✅ ProseMirror 架构 |
| 摘要 | `textarea#js_description` | ✅ 可用，选填 |
| 摘要/预览面板 | `.ProseMirror`（第1个，索引0） | ⚠️ **不要碰**，动它污染标题 |
| 保存按钮 | 文字含"保存为草稿"的 span/a/button | ✅ 遍历查找 |
| 封面 | `.cover_upload_btn` | ✅ 可用 |
| 封面上传 | `input[type='file'][accept*='image']` | ✅ 可用 |

### ⚠️ Kill Chrome 后 session 可能失效

强制杀掉 Chrome 进程（`Stop-Process -Name chrome -Force`）后，微信公众平台的 session 可能失效，需要重新 `cli.py login` 扫码。

**策略**：尽可能在同一个 Playwright context 内完成所有操作，不要关浏览器。如果必须重新打开，先 `cli.py status` 检查 session 是否有效。

### ⚠️ 长时间运行脚本的输出调试

背景进程中的 Python 输出默认被行缓冲，`print` 在进程退出前可能不可见。

```python
# ✅ 强制无缓冲输出
import os; os.environ["PYTHONUNBUFFERED"] = "1"

# ✅ 每个 print 立即刷新
print("消息", flush=True)

# ✅ 或写到文件同时打印
def log(msg):
    with open("draft_log.txt", "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
    print(msg, flush=True)
```

### ⚠️ 系统 Chrome 使用（不要用 playwright install）

```bash
# ❌ 不要做：Playwright自己的Chromium经常下载失败（锁文件bug+网络慢）
pip install playwright
playwright install chromium  # 会下载~300MB，且易失败

# ✅ 用系统 Chrome（已安装 C:\Program Files\Google\Chrome\）
# browser.py 中设置 channel='chrome' 即可
```

browser.py 关键配置：
```python
# 添加 --remote-debugging-port 可以恢复崩溃后的浏览器连接
launch_kwargs = {
    "headless": False,
    "channel": "chrome",
    "timeout": 30000,
    "args": ["--remote-debugging-port=9222"],
}
```

崩溃后恢复（另开终端）：
```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    page = browser.contexts[0].pages[0]
    print(page.url)  # 浏览器还在！
```

### ⚠️ Python路径

Windows Store 的 `python3` 在 git-bash 下 `-c` 命令报 exit 49。**必须使用 Hermes venv 的 Python**：
```bash
VENV_PYTHON=/c/Users/seanjob/AppData/Local/hermes/hermes-agent/venv/Scripts/python
```

### ⚠️ 封面图上传

使用 `set_input_files()` 绕过 OS 文件对话框，避免文件选择弹窗阻塞自动化。

### ⚠️ 品牌样式改动

所有色彩在 baize.py 的 COLORS 字典中集中定义。改颜色不需要动组件结构。如需新增组件类型，需同时修改 protocol.py（加类型常量）、ast.py（加解析逻辑）、baize.py（加渲染方法）。

---\n\n## 十一、相关文件\n\n| 文件 | 作用 |
|:----|:----|
| `cli.py` | 入口（login/status/publish 三个子命令） |
| `config.yaml` | 配置文件（公众号名/browser profile路径/默认标签） |
| `src/core/browser.py` | Playwright 浏览器管理器（launch_persistent_context + channel='chrome'） |
| `src/brand/protocol.py` | BCP协议常量 + AST数据结构（ContentNode类 + 8标签枚举 + 品牌色） |
| `src/brand/ast.py` | Markdown→语义树解析器（parse_markdown/标签切块/嵌套解析） |
| `src/brand/baize.py` | 语义树→品牌风格微信HTML渲染器（WechatRenderer + wrap_article） |
| `src/platforms/weixin/login.py` | 扫码登录 + session持久化（URL轮询120秒超时） |
| `src/platforms/weixin/draft.py` | 草稿创建（ClipboardEvent → ProseMirror #1 粘贴方案，5层保存按钮定位策略，标题污染检测） |
| `src/platforms/weixin/publish.py` | 预览 + 群发（当前不使用） |
| `sessions/browser-profile/` | Playwright持久化session目录（扫码后自动生成） |
| `preview_demo.html` | 品牌渲染测试预览文件 |
| `references/automated-publish-pitfalls.md` | 自动化存草稿路径避坑记录（2026-05-26验证） |
| `references/xiaozhuo-brand-extraction.md` | 小琢排版提取与复用指南 |
| `references/prosemirror-content-insertion.md` | ProseMirror 内容插入方案详情 |
| `references/bcp-design-system.md` | BCP 8标签设计系统（视觉权重/配色法则/设计决策记录，2026-05-22重建） |
| `references/image-prompt-template.md` | 给智启的生图提示词模板（四层结构：品牌名→场景→触点→设计语） |
| `references/xiaolvshu-6card-template.md` | 周日小绿书6卡标准格式（2026-05-26谷主确认） |


---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| 品牌引擎渲染异常 | Markdown语法错误或特殊符号导致HTML渲染失败 | 检查AST解析器输出，锁定错误行 | 🛑 STOP：退回原始Markdown，不渲染直接发 |
| CAPTCHA拦截 | WeChat登录时需要验证码 | 用CloakBrowser headless绕过 | 转小琢人工排版 |
| BCP标签缺失 | 文章写完没标BCP8标签 | 按栏目类型自动推断默认标签 | 标注「BCP待补」 |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 跳过AST验证直接渲染 | 语法错误导致排版崩溃 | 必须走完Markdown→AST→Render三步骤 |
| ❌ 在品牌引擎外改色板 | 品牌色不一致 | 必须用design-system中定义的色板 |
