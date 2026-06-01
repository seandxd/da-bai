# 白泽官网改版案例（2026-05-21）

> 实战记录：使用 ui-ux-pro-max-skill 方法论对 bz.yuxiuai.cn 进行GEO增强型改版

## 改版前状态

| 指标 | 值 |
|:----|:---|
| 首页大小 | 4.3KB |
| Google Fonts | ❌ 未导入 |
| CTA按钮 | ❌ 无 |
| 图片/案例展示 | ❌ 无 |
| 动效 | ❌ 静态 |
| JSON-LD | Organization（基础） |
| llms.txt | 28行 |

## 改版后状态

| 指标 | 值 |
|:----|:---|
| 首页大小 | 16.5KB（内容深度提升282%） |
| Google Fonts | ✅ Noto Serif SC + Noto Sans SC |
| CTA按钮 | ✅ 双CTA（了解服务 + 联系我们） |
| 案例展示 | ✅ 3个精选案例卡片 |
| 动效 | ✅ fadeInUp + 卡片悬停上移 |
| JSON-LD | ✅ Organization + ProfessionalService + serviceType + areaServed |
| llms.txt | 49行（含GEO标签标签） |

## 实施步骤

1. **源码分析** — 读取 index.html/llms.txt/sitemap.xml/nginx.conf，建立改版基准线
2. **产品类型匹配** — Creative Agency + Portfolio + Services 三类，匹配推荐模式
3. **设计系统输出** — 保留品牌暗金#8B6914基调，升级为深金棕+红铜点缀配色；字体引入宋体+黑体
4. **落地实施** — 重写index.html（16.5KB），增加 Hero CTA、统计区、案例卡片、深色CTA区块、GEO模块
5. **llms.txt增强** — 补充GEO标签、方法论细节
6. **sitemap更新** — 日期更新为2026-05-21
7. **部署** — scp -i ~/.ssh/id_hermes 到 47.93.89.1:/var/www/baize/
8. **验证** — 全站8个URL HTTP 200，17项检查全部通过

## 部署命令

```bash
scp -i ~/.ssh/id_hermes /本地路径/index.html root@47.93.89.1:/var/www/baize/index.html
scp -i ~/.ssh/id_hermes /本地路径/llms.txt root@47.93.89.1:/var/www/baize/llms.txt
scp -i ~/.ssh/id_hermes /本地路径/sitemap.xml root@47.93.89.1:/var/www/baize/sitemap.xml
```

## 关键教训

- **保留品牌色，微调升级优于推倒重来** — 白泽暗金色调已有辨识度，不要为了改版而改版
- **GEO内容层优先于视觉层** — llms.txt补充标签、JSON-LD结构化数据比动效更影响AI引用率
- **CTA转化路径是P0缺失** — 没有CTA的官网等于"请你看完就走" 
