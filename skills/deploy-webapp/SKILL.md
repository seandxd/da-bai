---
name: deploy-webapp
description: Deploy static web apps (games, tools, prototypes) to Aliyun ECS under bz.yuxiuai.cn/game/. Use when 少东家 asks to build/deploy a game, or when deploying any static HTML/JS/CSS app.
---

# Deploy Web App

## For 少东家's games

When 少东家 asks to build a game:

1. Generate the game as a single HTML file (all CSS+JS embedded)
2. Name it: `/var/www/baize/game/<slug>.html` (use kebab-case slug from game name)
3. Deploy:

```bash
scp -i ~/.ssh/id_hermes <local_html_path> root@47.93.89.1:/var/www/baize/game/<slug>.html
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "chmod 644 /var/www/baize/game/<slug>.html && restorecon /var/www/baize/game/<slug>.html 2>/dev/null"
```

4. Verify: `curl -sI https://bz.yuxiuai.cn/game/<slug>.html`
5. Send URL to 少东家: `https://bz.yuxiuai.cn/game/<slug>.html`

## For general static apps

Same flow — deploy to /var/www/baize/ or /var/www/rj.yuxiuai.cn/ as appropriate.
