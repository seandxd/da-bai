---
name: server-ops
description: Standardized Aliyun ECS operations — Nginx, SSL, DNS, static deployment, SSH troubleshooting, app backup/deploy/restart, Python backend hotfixes. Use when deploying sites, configuring Nginx, applying SSL certs, managing DNS records, troubleshooting SSH connectivity, backing up applications, deploying code changes, managing systemd/screen/pm2/docker services, or surgically patching a running Python backend.
---

<!-- Absorbed from: nginx-site-setup (2026-05-27), server-hotfix (2026-05-27) -->

# Server Ops

> Aliyun ECS: 47.93.89.1 | SSH key: ~/.ssh/id_hermes | root@47.93.89.1

---

## 1. SSH Connectivity Troubleshooting

When a user can't SSH in, diagnose by layer:

### Layer 1: TCP reachability
```bash
nc -zv <server_ip> 22
```
"Connection established" = TCP OK. "Connection refused" / timeout = blocked by security group.

### Layer 2: Differentiate cloud firewall vs server firewall
```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 '
  iptables -L INPUT -n --line-numbers 2>/dev/null
  nft list ruleset 2>/dev/null | head -20
  ufw status 2>/dev/null || echo "ufw not available"
'
```

| Pattern | Meaning | Action |
|---------|---------|--------|
| iptables INPUT policy ACCEPT + no rules | **No server firewall** | Restriction is at cloud security group |
| iptables has DROP/REJECT rules | Server firewall active | Add allow rule via iptables |
| TCP connected but SSH hangs at password | Security group OK, auth fails | Check sshd_config |

### Layer 3: Check security group source IP (home broadband dynamic IP)

When a user with **home broadband (non-static IP)** can't SSH in, their public IP may have changed since the last time the Aliyun security group rule was set.

**Diagnostic:**
```bash
# Check your current public IP
curl -s https://httpbin.org/ip | grep -oP '"origin":\s*"\K[^"]+'

# Check what IP the security group allows (if you can reach the Aliyun console or CLI)
# Or just compare: the security group rule you see in the console vs your current IP
```

**Fix — via Aliyun Web Console:**
1. Login to Aliyun Console → ECS → Security Groups
2. Find the rule for TCP:22/22
3. Change the `SourceCidrIp` from the old IP to your current IP (format: `xxx.xxx.xxx.xxx/32`)
4. Save → retry SSH

**Note:** Home broadband IP changes when the router/ONT reboots, not on every reconnect. It can be stable for days to weeks. No need to set up DDNS unless it changes too frequently.

### Layer 4: sshd_config audit
```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 '
  grep -E "^PasswordAuthentication|^PubkeyAuthentication|^ChallengeResponseAuthentication|^PermitRootLogin|^UsePAM" /etc/ssh/sshd_config
'
```

Key settings: `PasswordAuthentication yes` (needed for password users), `PermitRootLogin yes` (allows root SSH), `UsePAM yes` (can cause hangs if PAM is misconfigured). Restart sshd after changes: `systemctl restart sshd`.

---

## 2. Application Backup

```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "
  cd /var/www
  tar czf ~/<app>-backup-\$(date +%Y%m%d).tgz <app-directory>/
  cp <app-directory>/data/<db>.db ~/<app>-db-\$(date +%Y%m%d).bak
  ls -lh ~/<app>-backup-* ~/<app>-db-*
"
```

---

## 3. Deploy Code via SSH

### Option A: scp (preferred)
```bash
scp -i ~/.ssh/id_hermes <local_file> root@47.93.89.1:<server_path>
```

### Option B: cat heredoc (when scp unavailable)
```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 'cat > <server_path> << '"'"'EOF'"'"'
# Content — single-quoted heredoc, no shell expansion
EOF
'
```

### Verify
```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "wc -l <server_path> && python3 -c 'import ast; ast.parse(open(\"<server_path>\").read()); print(\"Syntax OK\")'"
```

---

## 4. Service Management

### Detect how a service runs
```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 '
  systemctl list-units --type=service --state=running 2>/dev/null | grep -i <app>
  screen -ls 2>/dev/null | grep <app>
  pm2 list 2>/dev/null | grep <app>
  docker ps --format "{{.Names}}" 2>/dev/null | grep <app>
  supervisorctl status 2>/dev/null | grep <app>
  ps aux | grep -E "<app|uvicorn|gunicorn" | grep -v grep
'
```

### Restart
```bash
# systemd (most common)
systemctl restart <service-name>

# screen: kill and re-launch
screen -S <session> -X quit; cd /var/www/<app> && screen -dmS <app> <command>

# pm2 / docker / supervisor
pm2 restart <app>
docker restart <container>
supervisorctl restart <app>
```

---

## 5. Aliyun CLI & Security Group

### Check CLI
```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 'which aliyun 2>/dev/null && aliyun configure list 2>/dev/null'
```

### Add SSH rules via CLI (requires AK)
```bash
aliyun ecs AuthorizeSecurityGroup --RegionId <region> --SecurityGroupId <sg-id> --IpProtocol tcp --PortRange 22/22 --SourceCidrIp <user-ip>/32
aliyun ecs AuthorizeSecurityGroup --RegionId <region> --SecurityGroupId <sg-id> --IpProtocol tcp --PortRange 22/22 --SourceCidrIp <user-ipv6>/128
```

---

## 7. Python Backend Hotfix — Remote Surgery

### Core Principle

```
backup → edit → syntax check → restart → health check → functional test
  ↑                                      |
  └────────── if fails, fix ────────────┘
```

### Step-by-step Workflow

#### Step 0: Gather Context
```bash
# Check what's running
systemctl status <service> --no-pager -n 10

# Find the project root (from systemd WorkingDirectory)
grep WorkingDirectory /etc/systemd/system/<service>.service

# Check current file structure / line counts
ls -la /var/www/<project>/app/routers/
wc -l /var/www/<project>/app/services/target.py
```

#### Step 1: Backup Everything
```bash
cd /var/www/<project>
tar czf ~/backup-$(date +%Y%m%d).tgz app/
cp app/services/target.py app/services/target.py.$(date +%Y%m%d).bak
```

#### Step 2: Edit — Prefer Python Over sed

**sed is fragile** for multi-line edits (quoting conflicts, indentation breakage). Better approach:

```python
# fix_script.py pattern:
with open("/var/www/.../file.py", "r") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if line.strip() == "target_string":
        lines.insert(i+1, "new_line\\n")
        break

with open("/var/www/.../file.py", "w") as f:
    f.writelines(lines)
```

Write locally, scp to server, run there:
```bash
write_file(path="fix.py", content="...")
scp -i ~/.ssh/id_hermes fix.py root@47.93.89.1:/tmp/fix.py
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "python3 /tmp/fix.py"
```

**Only use sed for single-line replacements:**
```bash
sed -i 's|old_text|new_text|' file.py
```

#### Step 3: Syntax Check Every Change
```bash
python3 -c "import ast; ast.parse(open('/path/to/file.py').read()); print('Syntax OK')"

# Or with project venv
/var/www/<project>/venv/bin/python3 -c "
import ast
ast.parse(open('/var/www/<project>/app/services/file.py').read())
print('Syntax OK')
"
```

#### Step 4: Restart Service
```bash
systemctl restart <service>
sleep 2
systemctl status <service> --no-pager -n 5
```
Look for: `Application startup complete`, no tracebacks.

#### Step 5: Verify Health + Functional
```bash
# Health endpoint (from server itself to isolate from Nginx)
curl -s http://127.0.0.1:<port>/api/health

# Functional test with representative data
curl -s -X POST http://127.0.0.1:<port>/api/<endpoint> \
  -H "Content-Type: application/json" \
  -d '{"field":"value"}'
```

#### Step 6: On 500 — Read Logs, Then Fix
```bash
journalctl -u <service> --no-pager -n 30 | tail -20
```

**Common Python 500 patterns:**

| Error | Likely Cause | Fix |
|-------|-------------|-----|
| `UnboundLocalError: cannot access local variable 'X' where it is not associated with a value` | Variable defined in one code branch but referenced in another | Move assignment outside conditional, or initialize with default before `if/else` |
| `ModuleNotFoundError` | Import path wrong or missing dependency in venv | Check `venv/bin/python3 -c "from module import X"` |
| `AttributeError: 'FieldInfo' object has no attribute 'name'` | Pydantic v1 vs v2 API difference | Use `.annotation` instead of `.name` on model fields |

#### Step 7: Iterate
If the fix didn't work: read the full error, check actual file content, fix, syntax check, restart, verify. If 3+ fixes failed, step back and question the approach.

### Hotfix Pitfalls

- **SSH quote escaping**: `cat > file << 'EOF'` over SSH with single quotes in code breaks. Write locally → scp → run remotely.
- **File permissions after SCP**: `chown nginx:nginx` and `chmod 644` for static files.
- **systemd WorkingDirectory**: Always verify — Python import resolution depends on it.

## Quick commands

```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "nginx -t && nginx -s reload"
ssh -i ~/.ssh/id_hermes root@47.93.89.1 "certbot certificates"
```

## Site directories

| Domain | Root | Config |
|--------|------|--------|
| bz.yuxiuai.cn | /var/www/baize/ | /etc/nginx/conf.d/baize.conf |
| rj.yuxiuai.cn | /var/www/<app>/ | /etc/nginx/conf.d/rj.yuxiuai.cn.conf |

## 6. New Site Setup (Detailed)

### Prerequisites

- SSH key access (`~/.ssh/id_hermes`)
- Nginx already installed and running on the server
- DNS A record already pointed to the server IP

### Step-by-step

#### Step 1: Create site root directory

```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 \
  "mkdir -p /var/www/DOMAIN && echo 'SITE_NAME - 建设中' > /var/www/DOMAIN/index.html"
```

#### Step 2: HTTP-only config (for certbot validation)

Write `/etc/nginx/conf.d/DOMAIN.conf` with this HTTP-only template:

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name DOMAIN;
    root /var/www/DOMAIN;
    index index.html;

    location ^~ /.well-known/acme-challenge/ {
        allow all;
        root /var/www/DOMAIN;
    }

    location / {
        try_files $uri $uri/ =404;
    }
}
```

Reload: `ssh -i ~/.ssh/id_hermes root@47.93.89.1 "nginx -t && nginx -s reload"`

#### Step 3: Get SSL certificate (standalone mode)

```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 \
  "systemctl stop nginx && \
   certbot certonly --standalone --preferred-challenges http \
     -d DOMAIN --register-unsafely-without-email \
     --non-interactive --agree-tos && \
   systemctl start nginx"
```

> **Why standalone?** The `--nginx` plugin fails because the config file references a non-existent cert path (chicken-and-egg). The `--webroot` plugin can hit SELinux permission issues. Standalone mode is most reliable.

#### Step 4: Full config (HTTP redirect + HTTPS)

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name DOMAIN;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name DOMAIN;
    root /var/www/DOMAIN;
    index index.html;

    ssl_certificate /etc/letsencrypt/live/DOMAIN/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/DOMAIN/privkey.pem;
    ssl_session_cache shared:SSL:1m;
    ssl_session_timeout 10m;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        try_files $uri $uri/ =404;
    }

    location ~* \.(jpg|jpeg|png|gif|ico|css|js|webp|svg|woff2?)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location = /llms.txt {
        add_header Content-Type text/plain;
    }
    location = /robots.txt {
        add_header Content-Type text/plain;
    }

    add_header X-Frame-Options SAMEORIGIN;
    add_header X-Content-Type-Options nosniff;
    add_header Referrer-Policy strict-origin-when-cross-origin;
}
```

#### Step 5: Fix SELinux context (Alibaba Cloud Linux / RHEL)

```bash
ssh -i ~/.ssh/id_hermes root@47.93.89.1 \
  "semanage fcontext -a -t httpd_sys_content_t '/var/www/DOMAIN(/.*)?' 2>/dev/null; \
   restorecon -Rv /var/www/DOMAIN/"
```

Without this, Nginx may return 403 even with correct file permissions.

#### Step 6: Verify

```bash
curl -sI https://DOMAIN
# Expected: HTTP/2 200
```

### New Site Pitfalls

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| SSL config references non-existent cert | `nginx -t` fails with `cannot load certificate` | Start with HTTP-only config, get cert first, then write full config |
| SELinux context | HTTPS returns 403, error log shows `Permission denied (13)` | Run `restorecon -Rv` on site root |
| Port 80 occupied (standalone mode) | certbot says "Could not bind TCP port 80" | Stop nginx first with `systemctl stop nginx` |
| ACME challenge 403 | Certbot webroot fails with 403 | Add explicit `location ^~ /.well-known/acme-challenge/` block with `allow all` |

## SELinux

```bash
chmod 644 <path> && restorecon <path>
```

---

## 失败模式与兜底树

| 失败现象 | 触发条件 | 一线修复 | 仍失败兜底 |
|:---------|:---------|:---------|:----------|
| SSH连接超时 | 网络/防火墙/密钥问题 | 检查网络连通性+密钥权限 | 🛑 STOP：标记服务器不可达，不继续操作 |
| SSH连接超时（服务器HTTP服务正常） | 家用宽带公网IP改变 → 安全组来源IP未更新 | 检查当前公网IP vs 安全组规则中的来源IP | 在阿里云控制台更新安全组SourceCidrIp为当前IP |
| Nginx配置错误 | 语法错误或端口冲突 | `nginx -t`检查语法 | 回滚到上一个备份配置 |
| SSL证书过期 | certbot自动续期失败 | 手动运行certbot renew | 临时降级到HTTP |

## 反例黑名单

| 行为 | 为什么不行 | 替代做法 |
|:-----|:----------|:---------|
| ❌ 直接rm文件 | 误删不可恢复 | 先用mv移到备份目录 |
| ❌ 在生产环境试命令 | 可能导致服务中断 | 先在staging验证 |
