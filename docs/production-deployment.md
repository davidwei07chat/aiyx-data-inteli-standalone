# 部署指南

## IP + 端口模式

默认 `docker-compose.yml` 面向没有域名的服务器，访问地址为：

```text
http://服务器IP:15179
```

该编排启动网关、后端、Playwright 爬虫和定时采集器。只有网关映射到宿主机，后端和爬虫只在 Docker 内网通信。

首次部署：

```bash
git clone https://github.com/davidwei07chat/aiyx-data-inteli-standalone.git
cd aiyx-data-inteli-standalone
cp .env.example .env
```

填写 `.env` 中的 `APP_ADMIN_PASSWORD_HASH` 和 `AI_API_KEY` 后启动：

```bash
docker compose up -d --build
docker compose ps
```

服务器防火墙放行 TCP `15179`。修改 `APP_HTTP_PORT` 可以更换宿主机端口；容器内部网关仍监听 80。

## 域名 HTTPS 模式

`docker-compose.prod.yml` 适合正式域名部署。配置 `APP_DOMAIN`、`ACME_EMAIL`、管理凭据和 AI 参数后执行：

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

域名必须已经解析到服务器，防火墙放行 TCP `80` 和 `443`。Caddy 会自动申请和续期证书。

## 服务说明

- `gateway`：静态前端、Basic Auth 和 `/api` 反向代理
- `backend`：FastAPI 业务服务
- `crawler`：Playwright 网页采集服务
- `scheduler`：按 `COLLECT_INTERVAL_SECONDS` 定时触发采集

## 持久化与备份

业务数据保存在 `aiyx_data_inteli_data` Docker Volume，Caddy 数据保存在独立 Volume。`config/` 和 `data/social-intel/` 使用项目目录挂载，便于配置和导入文件管理。

备份示例：

```bash
docker run --rm \
  -v aiyx-data-inteli_aiyx_data_inteli_data:/data \
  -v "$PWD:/backup" \
  alpine tar czf /backup/aiyx-data-$(date +%F).tgz -C /data .
```

## 更新与排障

```bash
git pull
docker compose up -d --build
docker compose logs -f
docker compose ps
```

不要提交 `.env`、`config/.env`、数据库文件或真实服务密钥。
