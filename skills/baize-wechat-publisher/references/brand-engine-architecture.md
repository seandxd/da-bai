# 白泽品牌渲染引擎 · 架构参考

> 为未来的渲染器扩展（小红书/抖音/知乎）提供协议+解析层的独立参考。
> 版本 v1.0.0 | 文件路径：`~/publishing-system/src/brand/`

---

## 完整调用管线

```python
# 方式一：分步（推荐）
from src.brand.ast import parse_markdown
from src.brand.baize import WechatRenderer, wrap_article

doc = parse_markdown(markdown_text)          # 1. Markdown → 语义树
body = WechatRenderer().render(doc)           # 2. 语义树 → 品牌HTML
full_html = wrap_article(body, title="标题")  # 3. 包装页首+页尾

# 方式二：一步到位
from src.brand.baize import markdown_to_wechat_html
html = markdown_to_wechat_html(markdown_text)

# 方式三：完整品牌包装
from src.brand.baize import markdown_to_wechat_with_brand
html = markdown_to_wechat_with_brand(
    markdown_text,
    add_header_footer=True,
    title="文章标题"
)
```

---

## AST 数据结构（protocol.py）

```python
@dataclass
class ContentNode:
    type: str        # 节点类型：scene/judgment/paragraph/heading 等
    tag: str|None    # 原始标签文本 [判断]，非标签块为 None
    text: str        # 原始文本
    children: list   # 子节点（支持递归嵌套）
    meta: dict       # 元数据（标题等级 h1-h6、列表序号等）

    def is_brand_component(self) -> bool   # 是否品牌组件节点
    def is_nestable(self) -> bool           # 是否允许嵌套
    def to_dict() / from_dict() / to_json() # 序列化
    def walk() -> generator                 # 深度优先遍历
```

---

## 解析策略（ast.py）

```
Markdown文本
     │
     ├─ 按标签切块（[判断]、[案例]等）
     │    ├─ 可嵌套标签（案例、方法）→ 递归解析内部内容
     │    └─ 不可嵌套标签 → 内容整体保留为text节点
     │
     └─ 无标签块 → 标准Markdown结构解析
          ├─ 标题 (h1-h6)
          ├─ 引用 (>)
          ├─ 有序列表 (1. 2.)
          ├─ 无序列表 (- *)
          ├─ 图片 (![alt](src))
          ├─ 分割线 (---/***/___)
          └─ 普通段落
```

### 核心函数

| 函数 | 作用 |
|:----|:-----|
| `parse_markdown(text) → ContentNode` | **主入口**：Markdown → AST根节点 |
| `has_baize_tags(text) → bool` | 检测文本是否含白泽标签 |
| `_detect_tag(line) → str\|None` | 检测一行是否以标签开头（按长度降序防误匹配） |
| `_parse_tag_block(tag, text) → ContentNode` | 解析单个标签块 |
| `_parse_standard_markdown(text) → list[ContentNode]` | 解析纯Markdown块 |
| `_parse_internal_content(text) → list[ContentNode]` | 递归解析嵌套内容 |

---

## 渲染器类结构（baize.py）

```python
class WechatRenderer:
    def render(self, doc: ContentNode) -> str        # 主入口
    def _render_node(self, node: ContentNode) -> str  # 分派到具体方法

    # 品牌组件渲染（8个）
    _render_brand_component(node)
    _render_component_inner_text(node, type)
    _render_structured_content(text, type)  # 案例/方法保留结构
    _render_simple_content(text)

    # 标准Markdown渲染
    _render_paragraph(node)     # 15号深灰正文，行距1.75
    _render_heading(node)       # h1居中赭石/h2左边框/h3下划线
    _render_blockquote(node)    # 左4px赭石竖线+浅陶背景
    _render_unordered_list(node)
    _render_ordered_list(node)
    _render_image(node)
    _render_hr(node)

    # 内联
    _inline_md(text) → str        # **粗体**→深绿, *斜体*→赭石, [链接]→金色下划线
    _fill_colors(text) → str      # 模板占位符 → 品牌色值
```

---

## 平台移植指南

如需支持新平台（小红书/抖音/知乎）：

1. **不改 protocol.py** — 协议常量和 AST 数据结构与平台无关
2. **不改 ast.py** — 解析逻辑不依赖渲染目标
3. **新建渲染器** — 继承 `BaizeRenderer` 基类：
   ```python
   from src.brand.protocol import BaizeRenderer
   class XiaohongshuRenderer(BaizeRenderer):
       def render(self, doc: ContentNode) -> str:
           # 小红书风格的HTML
   ```
4. **注册到 cli.py** — 加 `--platform` 参数选择渲染器

---

## v1.0.0 限制

- 无表格渲染支持（微信公众号对表格支持有限）
- 无代码块高亮（wx编辑器对<pre>支持不稳定）
- 图片仅支持标准 `![alt](src)` 语法，不支持宽度控制
- 组件嵌套最多2层（案例内的引用或列表）
