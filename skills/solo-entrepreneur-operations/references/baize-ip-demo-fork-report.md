# baize-ip-demo Fork改造报告

> 基于 culture-tech-art-demo 改造为白泽造物·文化IP数智活化推演室
> 2026-05-07 → 05-08

## 来源项目

- **名称**: culture-tech-art-demo
- **作者**: xiaoconggong-cmyk (GitHub)
- **⭐**: 0
- **描述**: Gradio多页面Demo，AIGC生成+文化IP问答+商业报告输出
- **许可证**: MIT

## 改造范围

| 文件 | 改动内容 |
|------|---------|
| main.py | 品牌、标题、Windows路径→Linux路径 |
| pages/page_aigc.py | 示例改为虫小绿/触身历史/非遗 |
| pages/page_rag.py | 品牌→白泽造物，示例改为在地文化场景 |
| pages/page_agent.py | 产品线对齐白泽定价，示例改为社区场景 |
| workflow_graph.py | 去掉硬编码API key → os.getenv()，输出模板对齐产品线 |
| comfyui_client.py | 提示词模板改为虫小绿/触身历史/非遗 |
| knowledge_base.py | 基因标记→白泽造物 |
| sample_ip.txt | 全量替换为白泽6个项目数据 |
| README.md | 全量重写 |

## DeepSeek API适配

用户只有DeepSeek密钥，没有OpenAI/硅基流动。改造点：

| 改动 | 原值 | 改后 |
|------|------|------|
| `openai_api_base` | `https://api.siliconflow.cn/v1` | `https://api.deepseek.com/v1`（默认） |
| `model` | `Qwen/Qwen2.5-7B-Instruct` | `deepseek-chat`（默认） |
| API key变量 | `OPENAI_API_KEY` | `DEEPSEEK_API_KEY`（优先读取，fallback到OPENAI_API_KEY） |
| .env模板 | 单provider | 三provider模板（DeepSeek/SiliconFlow/OpenAI） |

**关键原理**：`ChatOpenAI`（langchain-openai）兼容所有OpenAI格式的API。只需改两个参数即可换provider：
```python
ChatOpenAI(
    model=os.getenv("LLM_MODEL", "deepseek-chat"),
    openai_api_key=os.getenv("DEEPSEEK_API_KEY", ""),
    openai_api_base=os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com/v1")
)
```

## 跨平台兼容修复

| 问题 | 修复 |
|------|------|
| Gradio临时目录用了Unix路径(`/tmp/gradio_temp`) | 用 `sys.platform` 判断，Windows走 `C:\Users\seanjob\.hermes\gradio_temp` |
| sentence-transformers从HuggingFace自动下载模型（无需API） | ✅ 知识库跑完整套RAG不需要任何外部API |
| ComfyUI需要本地服务（8188端口） | 无服务时自动降级为模拟图像输出 |

## .env.example设计方案

提供三档provider模板，用户只用填自己的密钥：

```dotenv
# DeepSeek（推荐，默认）
DEEPSEEK_API_KEY=你的密钥
LLM_MODEL=deepseek-chat

# 硅基流动（备选）
# OPENAI_API_KEY=你的密钥
# OPENAI_BASE_URL=https://api.siliconflow.cn/v1
# LLM_MODEL=Qwen/Qwen2.5-7B-Instruct

# OpenAI（备选）
# OPENAI_API_KEY=你的密钥
# OPENAI_BASE_URL=https://api.openai.com/v1
# LLM_MODEL=gpt-4o-mini
```

## GitHub推送踩坑记录

### 问题：HTTPS推送失败（403 / TLS连接断开）

GitHub在国内网络环境下，HTTPS推送可能因以下原因失败：
- **细粒度PAT**（`github_pat_`开头）：即使API显示有admin权限，git push仍403
- **经典PAT**（`ghp_`开头）：正确但可能因网络（GnuTLS）中断
- **仓库默认分支名不匹配**：远程`main` vs 本地`master`

### 解决方案：SSH密钥 + GIT_SSH_COMMAND

```bash
# 1. 生成SSH密钥
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N "" -C "描述文字"

# 2. 公钥添加到 https://github.com/settings/keys
cat ~/.ssh/id_ed25519.pub

# 3. 配置SSH remote
git remote set-url origin git@github.com:用户名/仓库名.git

# 4. 推送时指定SSH密钥（如果默认不生效）
GIT_SSH_COMMAND="ssh -i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes" git push -u origin main

# 5. 可选：写入~/.ssh/config避免每次手动指定
echo "Host github.com
  IdentityFile ~/.ssh/id_ed25519
  IdentitiesOnly yes" >> ~/.ssh/config
```

### ⚠️ WSL SSH key路径坑

Hermes Docker内，`~/.ssh/` 在 `/home/hermes/.ssh/`，但SSH client可能去 `/opt/data/.ssh/` 找密钥。如果 `ssh -T git@github.com` 提示Permission denied但密钥已添加：

```bash
# 复制密钥到SSH实际查找的目录
cp ~/.ssh/id_ed25519* /opt/data/.ssh/
# 验证
ssh -T git@github.com
# → Hi username! You've successfully authenticated...
```

## 部署方式

```bash
git clone https://github.com/seandxd/baize-ip-demo.git
cd baize-ip-demo
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# cp .env.example .env 并填入API key
python main.py
```

## 后续待优化

- ✅ 已推送到 `github.com/seandxd/baize-ip-demo`
- 部署ComfyUI + FLUX.1环境以实现真实AIGC图像生成
- 知识库数据更新为白泽真实客户案例
