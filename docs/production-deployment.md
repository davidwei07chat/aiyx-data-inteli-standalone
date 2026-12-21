# 部署指南

## IP + 端口模式

默认 `docker-compose.yml` 适用于没有域名的服务器，访问地址为：

```text
http://服务器IP:15179
```

### 环境要求

- Linux 服务器（建议 Ubuntu 22.04/24.04）
- Docker Engine 与 Docker Compose Plugin（命令为 `docker compose`）
- 防火墙开放 TCP `15179`
- AI API Key 为可选项；不填写时仍可使用基础非 AI 功能

宿主机无需安装 Python、Node.js、Caddy 或 Playwright。Compose 会构建并启动 `gateway`、`backend`、`crawler` 和 `scheduler` 服务。

### 安装启动

```bash
git clone https://github.com/davidwei07chat/aiyx-data-inteli-standalone.git
cd aiyx-data-inteli-standalone
cp .env.example .env
```

管理员账号、邮箱和密码不再通过 `.env`、Caddy Basic Auth 或密码哈希配置。需要 AI 报告时，在启动前将 `AI_API_KEY` 填入 `.env`；`AI_API_BASE` 和 `AI_MODEL` 可按服务商调整。

```bash
docker compose up -d --build
docker compose ps
```

访问 `http://服务器IP:15179`：

1. 首次访问显示管理员初始化表单，填写管理员账号、邮箱和密码。
2. 密码至少 10 位，并且同时包含英文字母和数字。
3. 初始化成功后界面转到登录页，使用刚创建的账号和密码登录。
4. 后续重启或升级后直接登录，不需要重新初始化。

初始化状态、密码哈希和会话数据写入 `/app/data/auth.db`，映射到持久化应用数据卷。不要删除该数据卷，否则管理员账户和业务数据都会丢失。登录会话通过 HttpOnly Cookie 保存，默认 12 小时过期；登出会撤销当前会话。

### 配置项

常用 `.env` 项：

- `APP_DOMAIN=:80`：IP + 端口模式下 Caddy 的监听地址
- `APP_HTTP_PORT=15179`：宿主机 HTTP 端口
- `AI_API_KEY`：可选的 AI 服务密钥
- `AI_API_BASE`、`AI_MODEL`：AI 服务端点和模型
- `COLLECT_INTERVAL_SECONDS`：自动采集间隔（秒）
- `CRAWLER_CONCURRENCY`：爬虫并发配置

`.env.example` 是模板；实际密钥只保存在服务器本地 `.env`，不要提交到 Git。

## 域名 HTTPS 模式

配置 `.env` 中的 `APP_DOMAIN` 为已解析到本服务器的域名，并填写 `ACME_EMAIL`，再启动生产 Compose：

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

域名 A/AAAA 记录应指向服务器，防火墙开放 TCP `80` 和 `443`。Caddy 负责 HTTPS 证书申请与续期。管理员仍在首次访问的网页初始化流程中创建，不使用 Basic Auth。

## 服务说明

- `gateway`：提供前端静态资源、HTTP/HTTPS 网关和 `/api` 反向代理
- `backend`：FastAPI 业务 API、管理员认证和数据存储
- `crawler`：网页采集服务
- `scheduler`：按 `COLLECT_INTERVAL_SECONDS` 定时触发采集

## 持久化与备份

业务数据库、管理员认证数据库和运行数据保存在应用数据 Docker Volume（默认 `aiyx_data_inteli_data`）；Caddy 数据保存在独立 Volume。`config/` 和 `data/social-intel/` 使用项目目录挂载。

停止服务不会删除数据：

```bash
docker compose down
```

备份示例：

```bash
docker run --rm \
  -v aiyx-data-inteli_aiyx_data_inteli_data:/data \
  -v "$PWD:/backup" \
  alpine tar czf /backup/aiyx-data-$(date +%F).tgz -C /data .
```

避免使用 `docker compose down -v`，除非确实要清空管理员账户和业务数据。

## 更新与排障

```bash
git pull
docker compose up -d --build
docker compose logs -f
docker compose ps
```

如果访问初始化页面失败，先检查 `docker compose ps` 和 `docker compose logs backend gateway`。如果部署已初始化但忘记密码，目前应保留认证数据库并走受控的服务器端恢复流程；不要通过重新运行初始化表单覆盖已有管理员。
