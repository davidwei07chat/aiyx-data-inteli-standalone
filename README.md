# AiYX DATA INTELI

面向行业情报、舆情风险和市场动态的多源采集与分析平台。

## 快速部署：服务器 IP + 15179 端口

默认部署模式不要求域名，启动后通过下面的地址访问：

```text
http://服务器IP:15179
```

### 1. 服务器准备

- Linux 服务器，建议 Ubuntu 22.04/24.04
- Docker Engine
- Docker Compose Plugin，可执行 `docker compose`
- 防火墙放行 TCP `15179`
- 可用的 AI API Key

宿主机不需要单独安装 Python、Node.js、Nginx 或 Playwright，相关依赖会在 Docker 构建阶段安装。

### 2. 克隆并配置

```bash
git clone https://github.com/davidwei07chat/aiyx-data-inteli-standalone.git
cd aiyx-data-inteli-standalone
cp .env.example .env
```

编辑 `.env`，至少填写：

```env
APP_DOMAIN=:80
APP_HTTP_PORT=15179
APP_ADMIN_USER=admin
APP_ADMIN_PASSWORD_HASH=你的Caddy密码哈希
AI_API_KEY=你的AI接口密钥
AI_API_BASE=https://api.openai.com/v1
AI_MODEL=gpt-4.1-mini
```

生成管理密码哈希：

```bash
docker run --rm caddy:2.10.2-alpine \
  caddy hash-password --plaintext '你的管理密码'
```

将哈希写入 `.env` 前，把其中每个 `$` 替换为 `$$`。

### 3. 启动

```bash
docker compose up -d --build
docker compose ps
```

浏览器访问：

```text
http://服务器IP:15179
```

服务器本机也可以访问 `http://127.0.0.1:15179`。

## 持久化

默认 Compose 会持久化以下内容：

- 业务数据库和运行数据：`aiyx_data_inteli_data`
- Caddy 数据和配置：`aiyx_data_inteli_caddy_data`、`aiyx_data_inteli_caddy_config`
- 项目配置：服务器目录下的 `config/`
- 社媒 JSON 导入目录：`data/social-intel/`

停止服务不会删除数据：

```bash
docker compose down
```

备份业务数据：

```bash
docker run --rm \
  -v aiyx-data-inteli_aiyx_data_inteli_data:/data \
  -v "$PWD:/backup" \
  alpine tar czf /backup/aiyx-data-$(date +%F).tgz -C /data .
```

## 域名 HTTPS 模式

如果需要正式公网 HTTPS 访问，将 `.env` 改为：

```env
APP_DOMAIN=intel.example.com
ACME_EMAIL=admin@example.com
```

然后使用：

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

域名的 A/AAAA 记录必须已解析到服务器，防火墙需要放行 TCP `80` 和 `443`。

## 日常运维

```bash
docker compose logs -f
docker compose restart
docker compose up -d --build
docker compose ps
```

不要将 `.env`、`config/.env` 或任何真实 API Key 提交到 Git。
