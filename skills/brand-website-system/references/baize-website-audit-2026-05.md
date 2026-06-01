# 白泽官网审计报告（2026-05-21）

> 源URL: https://bz.yuxiuai.cn
> 审计方法: HTTP请求分析 + 内容结构解析

---

## 基本信息

| 项目 | 值 |
|:----|:---|
| 域名 | bz.yuxiuai.cn |
| 页面数量 | 6（首页 / about / services / cases / llms.txt / blog×1） |
| 首页大小 | ~4.3KB（极小） |
| 最后更新 | 2026-05-16 |
| sitemap | ✅ 有，URL结构完整 |
| llms.txt | ✅ 有（GEO准备） |

---

## 页面结构（首页）

```
Header Nav: 首页 | 最新 | 服务 | 案例 | 文章
─
Hero区: "白泽造物 · 在地文化IP活化伙伴"
        "让文化资源变成内容资产"

About区: 公司介绍（1段）
         核心宣言："我们不做传播——我们做活化"
         谷主金句引文

Services区: 四大业务卡片
          IP活化 | AI共创 | 品牌新生 | 文化营造

Why Baize区: 白泽神兽寓意
             核心价值观

Footer: 微信引导 | 版权信息
```

---

## 设计评估

### ✅ 做得好的

| 项目 | 说明 |
|:----|:-----|
| 文案定位清晰 | 金句有传播力，核心信息层次分明 |
| llms.txt | 已配，GEO意识在线 |
| sitemap.xml | 完整 |
| 语义化标题 | H1-H3 使用正确 |
| 业务展示 | 四大服务卡片布局 |

### ❌ 缺失/待优化

| 项目 | 影响 | 建议 |
|:----|:-----|:-----|
| 无品牌配色系统 | 视觉辨识度弱 | 定义白泽色板（墨绿+金色+暖白） |
| 无字体系统 | 默认字体无调性 | 搭配中文字体（如Noto Serif SC） |
| 无品牌Logo | 品牌识别缺失 | 至少一个文字Logo SVG |
| 无CTA按钮 | 无转化入口 | Hero区+底部 加"咨询合作"按钮 |
| 无动画/交互 | 页面静态，体验平淡 | 加滚动渐入、悬停动效（≤300ms） |
| 无OpenGraph丰富化 | 社交分享效果弱 | 加og:image/site_name/type |
| 无JSON-LD结构化数据 | GEO未充分利用 | 加Organization/WebSite Schema |
| 无案例详情页 | 案例展示能力弱 | 案例卡片→详情页跳转 |
| 仅1篇博客 | 内容产能未体现 | 同步公众号文章到网站 |
| 移动端未验证 | 潜在体验风险 | 跑一次移动端测试 |
| 无访问统计 | 无法衡量效果 | 加基础分析工具 |

---

## GEO视角的优先级排序

| 优先级 | 事项 | 对应skill |
|:------|:-----|:----------|
| P0 | 增加JSON-LD结构化数据（Organization+WebSite） | baize-geo |
| P0 | 增加og:image改善社交分享 | brand-website-system |
| P1 | 定义品牌设计系统（色板+字体） | brand-website-system → ui-ux-pro-max |
| P1 | 增加CTA按钮和转化入口 | brand-website-system |
| P2 | 移动端适配验证+修复 | brand-website-system |
| P2 | 补充博客内容（同步公众号） | content-automation-pipeline |
| P3 | 动效+交互升级 | brand-website-system |
| P3 | 案例详情页 | brand-website-system |

---

## 配合工具

| 工具 | 用途 |
|:----|:-----|
| ui-ux-pro-max Design System Generator | 生配色/字体/模式规范 |
| lovart-design-agent | 出配图/封面/品牌视觉素材 |
| baize-geo skill | GEO审计+llms.txt+结构化数据 |
| content-automation-pipeline | 博客内容同步 |
