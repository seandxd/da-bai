# OpenCLI 研究记录（2026-05-22）

> **研究目的**：评估 OpenCLI (jackwener/OpenCLI) 的架构能否补强白泽 content-pipeline。
> **结论**：架构借鉴价值 > 直接使用。核心吸收点——适配器模式。

## 基本信息

- **项目**：[jackwener/OpenCLI](https://github.com/jackwener/OpenCLI)
- **安装**：`npm install -g @jackwener/opencli`
- **版本**：v1.8.0
- **概念**：把网页/App/本地工具统一变成 CLI 命令的"命令行超级枢纽"

## 架构特点（可借鉴的）

### 1. 适配器模式

每个网站一个独立 `.js` 文件，统一接口：

```js
cli({
  site: 'weixin',           // 站点名
  name: 'search',           // 命令名
  access: 'read',           // 读写模式
  strategy: Strategy.PUBLIC,// 策略：PUBLIC | COOKIE | INTERCEPT | UI
  browser: true,            // 是否需 Chrome Bridge
  args: [...],              // 参数声明
  columns: [...],           // 输出列
  func: async (page, args) => { ... }
})
```

**白泽的吸收** → `scripts/source-adapter/` 目录下的适配器系统。

### 2. 策略分层

| 策略 | 用途 | 白泽对应 |
|:----|:-----|:---------|
| PUBLIC | 公开API/页面 | 36氪RSS、百度热搜 |
| COOKIE | 需登录态 | 微信搜狗搜索 |
| INTERCEPT | 网络拦截 | (暂未使用) |
| UI | 界面自动化 | bb-browser 浏览器操作 |

### 3. 两阶段执行

- `browser: false` → 纯 HTTP 请求，零依赖
- `browser: true` → 复用 Chrome 已登录态，处理需 JS 渲染/登录的平台

### 4. AI Skills 生态（npx skills）

OpenCLI 有 6 个配套 AI Agent skills：
- `opencli-usage` (10.7K) — 教 AI 怎么用
- `opencli-adapter-author` (6.6K) — AI 自动写适配器
- `opencli-autofix` (8.5K) — 自动修复失效适配器
- `opencli-browser` (8.8K) — 浏览器操作指南
- `smart-search` (9.6K) — 智能搜索
- `opencli-explorer` (4K) — 探索

验证了 Hermes skill 生态方向是对的。

## 环境实测结果

- **安装**：`npm install -g @jackwener/opencli` ✅ 成功
- **Daemon**：运行正常（port 19825）
- **Chrome Bridge**：❌ 未安装扩展（需手动下载 Chrome 扩展加载）
- **143个 site adapters**：已就绪
- **13个 external CLIs**：gh, docker, vercel, obsidian 等
- **7个 app adapters**：Cursor, Notion, ChatGPT App, 豆包等

## 不适合直接接入白泽的原因

1. 解决"操作网站的效率问题"，白泽解决"内容判断和分发的质量问题"
2. 核心能力（143 站 CLI）与白泽的目标用户（社区/街道/乡村）不重叠
3. 需要 Chrome 扩展才能发挥完整能力，维护成本>收益

## 白泽机会

- **适配器模式** → 已落地到 `scripts/source-adapter/`
- **AI 自动修复失效源** → 后续可扩展
- **skill 分发生态** → 白泽核心 skill 保持私有，方法论框架可参考
