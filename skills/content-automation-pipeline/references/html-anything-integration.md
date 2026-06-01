# html-anything 集成指南

> **项目**：nexu-io/html-anything — Apache-2.0，1928⭐（2026-05-16）
> **核心理念**：Markdown 是草稿，HTML 是交付物。用 AI agent 直接生成 HTML（小红书卡/PPT/海报/数据报告等），一键复制到公众号/知乎/小红书。
> **仓库**：https://github.com/nexu-io/html-anything

## 适用场景

| 白泽内容类型 | html-anything 模板 | 效果 |
|-------------|-------------------|------|
| **周六小绿书观点卡** | `card-xiaohongshu`（1080×1440竖版） | 多张连排图文卡，莫兰迪配色，emoji+短句 |
| **周日方法论框架图** | `deck-*` 20套PPT模板 | 导出 `.pptx` / PDF |
| **周四案例配图** | `magazine-poster` / `poster-hero` | 精配1-3张案例对比图 |
| **提案/沙龙PPT** | `deck-guizang-editorial`、`deck-swiss-international` | 12-20页专业deck |
| **数据报告** | CSV/Excel粘贴→可视化报告 | 自动生成图表页面 |
| **公众号/知乎文章** | `article-magazine` | 内联CSS后一键粘贴 |

## Windows 安装步骤（已验证）

### 前置条件
- Node.js ~22（安装位置：`~/AppData/Local/node22/`，与系统Node 20隔离）
- npm（Node 22自带）

### 完整安装序列

```bash
# 1. 克隆项目
cd ~/AppData/Local/hermes/
git clone https://github.com/nexu-io/html-anything.git

# 2. 安装依赖（用Node 22的npm）
/c/Users/seanjob/AppData/Local/node22/node.exe \
  /c/Users/seanjob/AppData/Local/node22/node_modules/npm/bin/npm-cli.js \
  install

# 3. 安装SWC原生模块（Windows必要）
/c/Users/seanjob/AppData/Local/node22/node.exe \
  /c/Users/seanjob/AppData/Local/node22/node_modules/npm/bin/npm-cli.js \
  install @next/swc-win32-x64-msvc

# 4. 修复 Next.js 配置（TS→纯JS）
cd ~/AppData/Local/hermes/html-anything
mv next.config.ts next.config.mjs
# 将next.config.mjs内容替换为纯JS（移除TypeScript类型标注）

# 5. 启动
/c/Users/seanjob/AppData/Local/node22/node.exe \
  /c/Users/seanjob/AppData/Local/node22/node_modules/npm/bin/npm-cli.js \
  run dev
# → http://localhost:3000
```

### 故障排查

| 症状 | 原因 | 修复 |
|------|------|------|
| `next dev` 无输出/卡住 | Node 20不兼容Next 16 | 用Node 22运行（`~/AppData/Local/node22/node.exe`） |
| `Attempted to load ... swc ... not installed` | SWC原生模块缺失 | `npm install @next/swc-win32-x64-msvc` |
| `SyntaxError: Unexpected token 'export'` | next.config.ts是TS语法 | 改为next.config.mjs + 移除类型标注 |
| `pnpm install` 报 `packages field missing` | pnpm-workspace.yaml缺字段 | 用npm替代，或给yaml加 `packages: ['.']` |

## 使用方式

html-anything 提供两种使用路径：

### 路径A：通过AI agent CLI生成（需安装Claude Code/Codex等）

1. 在左侧编辑器粘贴Markdown/CSV等原料
2. 选择模板类型（小红书卡/PPT/海报等）
3. 点击生成 → agent自动输出HTML
4. 预览→导出（.html / .png / .pptx / 一键粘贴到公众号/知乎/小红书）

### 路径B：直接用已有模板（无需agent CLI）

html-anything 的模板文件在 `src/app/surfaces/` 和 `src/skills/` 目录下，可直接复制模板HTML修改使用。对Hermes Agent而言，Hermes本身就可以生成HTML页面（通过design-md / claude-design等skill），然后在html-anything中预览+导出。

## 注意事项

- html-anything 本身只是一个编排UI，核心生成能力依赖外部的AI coding agent（Claude Code / Codex / Gemini CLI等）
- 没有agent CLI时，仍可作为模板预览+导出工具使用
- 生成的HTML依赖Tailwind CDN和Google Fonts CDN渲染，预览和导出需要联网
- 生成的小红书卡片可直接在小红书/微信发布使用
- PPT导出通过pptxgenjs实现（每页渲染为全屏PNG嵌入PPT）
