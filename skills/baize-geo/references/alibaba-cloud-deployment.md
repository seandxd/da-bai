# 阿里云服务器部署白泽造物GEO网站

## 服务器信息
- **IP**: 47.93.89.1
- **系统**: Alibaba Cloud Linux 3（RHEL系）
- **包管理器**: dnf
- **SSH**: 已配密钥免密（key: `~/.ssh/id_hermes`）

## 环境
- Nginx 1.20.1（系统安装，非docker）
- Certbot + Let's Encrypt
- Docker 容器 `nginx-app` 已占80/443端口，系统nginx接管白泽网站

## 完整部署步骤

### 1. 域名DNS
阿里云控制台添加 A 记录 `bz` → 服务器IP

### 2. 安装Nginx
```bash
dnf install -y nginx
systemctl start nginx && systemctl enable nginx
```

### 3. SSL证书（Let's Encrypt）
```bash
# 停掉占80端口的服务
docker stop nginx-app && docker update --restart=no nginx-app

# 申请证书（standalone模式）
certbot certonly --standalone -d bz.yuxiuai.cn --non-interactive --agree-tos --email 你的邮箱

# 恢复docker
docker start nginx-app && docker update --restart=always nginx-app  # 如果有用
```
证书路径：`/etc/letsencrypt/live/bz.yuxiuai.cn/fullchain.pem` + `privkey.pem`

### 4. Nginx虚拟主机
创建 `/etc/nginx/conf.d/baize.conf`：
- HTTP→HTTPS 301跳转
- SSL证书指向Let's Encrypt路径
- 根目录 `/var/www/baize`
- 静态资产生效期30天
- GEO文件专用location块

### 5. ⚠️ 权限陷阱
```bash
# 关键：父目录必须755！nginx 用户需要x权限向下遍历
chmod 755 /var/www/

# 站点文件和目录所有权
chown -R nginx:nginx /var/www/baize
chmod 755 /var/www/baize
chmod 644 /var/www/baize/*.html /var/www/baize/*.txt /var/www/baize/*.xml /var/www/baize/*.json
```

### 6. 验证
```bash
nginx -t && systemctl reload nginx
curl -sI https://bz.yuxiuai.cn | head -3  # 应返回 200
```

## 常见问题

| 问题 | 原因 | 解决 |
|:----|:-----|:-----|
| Port 80 被占用 | docker容器 | `docker stop nginx-app` |
| SSL证书申请超时 | 安全组未开放80 | 阿里云安全组入方向加80/443 |
| 部署后404但文件存在 | `/var/www/` 父目录权限不足 | `chmod 755 /var/www/` |
| SSH 密码忘了 | 初始未记录 | 阿里云控制台重置实例密码 |
