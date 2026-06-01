# 白泽素材源适配器规范 v1

> **借鉴自**：OpenCLI (jackwener/OpenCLI) 的 site adapter 模式
> **定位**：content-pipeline 的素材源采集层，每个源一个独立适配器
> **原则**：声明式元数据 + 标准化采集接口 + 统一输出格式

---

## 适配器接口规范

每个适配器是一个 Python 模块（`.py` 文件），必须暴露以下接口：

### 元数据（模块级变量）

```python
# 必填
ADAPTER_ID = 'xianglian-hub'       # 唯一ID，小写连字符
ADAPTER_NAME = '乡链Hub'            # 可读名称
ADAPTER_PLATFORM = 'weixin'        # weixin | rss | api | manual
ADAPTER_STRATEGY = 'browser'       # browser | http | manual

# 选填
ADAPTER_DESCRIPTION = '在地文化品牌发现与传播公众号'
ADAPTER_SCHEDULE = 'weekly'        # daily | weekly | ondemand
ADAPTER_ICON = '🌐'
```

### 采集函数

```python
async def collect(ctx: CollectorContext) -> list[ArticleItem]:
    """
    采集素材。
    
    Args:
        ctx: 采集上下文，提供工具接口
    
    Returns:
        文章列表，每篇按 ArticleItem 格式
    """
    ...
```

### CollectorContext

```python
@dataclass
class CollectorContext:
    """采集上下文——提供各种采集手段"""
    browser: BrowserHelper    # 浏览器操作（strategy=browser时可用）
    http: HttpHelper          # HTTP请求（strategy=http时可用）
    limit: int = 10           # 最大采集条数
    config: dict = {}         # 适配器自定义配置
    
    # 日志
    async def log(self, level: str, msg: str): ...
```

### ArticleItem 输出格式

```python
@dataclass
class ArticleItem:
    """采集结果条目——统一输出格式"""
    title: str                  # 标题
    url: str                    # 原文链接
    summary: str                # 摘要/描述（前200字）
    source_id: str              # 适配器ID
    source_name: str            # 适配器名称
    publish_date: str | None    # 发布日期（ISO格式，可选）
    content_type: str = 'article'  # article | video | image | post
    tags: list[str] = field(default_factory=list)  # 自动提取的标签
    raw_data: dict | None = None  # 原始采集数据（可选，用于深度处理）
```

---

## 采集策略说明

| 策略 | 适用场景 | 实现方式 | 依赖 |
|:----|:---------|:---------|:-----|
| `browser` | 需要登录/JS渲染的平台 | 通过 Chrome Bridge / Playwright | 浏览器扩展 |
| `http` | 有公开API/Feed的平台 | curl / requests | 网络可达 |
| `manual` | 无法自动化的平台 | 返回空→提示手动采集 | 无 |

---

## 适配器生命周期

```
注册（在adapters.yaml列名）
  ↓
调度（cron按schedule触发）
  ↓
运行（adapter.py调用collect()）
  ↓
输出（统一ArticleItem格式）
  ↓
去重（adapter.py自动去重）
  ↓
写入素材池（追加到素材池文件）
  ↓
可选的诊断（collect失败时调用diagnose）
```

---

## HTTP vs 浏览器策略选择

| 条件 | 推荐策略 |
|:----|:---------|
| 目标平台有公开RSS/API | `http` |
| 目标平台需登录才能访问 | `browser`（复用Chrome登录态） |
| 目标平台需JS渲染 | `browser` |
| 手动采集 | `manual` |

---

## 新增适配器步骤

1. 在 `scripts/source-adapter/` 下新建 `<id>.py`
2. 实现上述接口
3. 在 `adapters.yaml` 注册
4. 运行 `python3 adapter.py test <id>` 验证

---

## 与 OpenCLI 的关键区别

| OpenCLI | 白泽适配器 |
|:--------|:-----------|
| 面向通用网站操作（搜索/下载/发帖） | 面向内容采集（提取文章/信号/案例） |
| 依赖 Chrome Bridge 扩展 | HTTP优先，浏览器备选 |
| 输出 table/json/yaml/md/csv | 统一 ArticleItem 格式 |
| 需每次调用都打开浏览器 | 一次采集，批量输出 |
