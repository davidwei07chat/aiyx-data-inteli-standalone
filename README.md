# AiYX DATA INTELI

面向行业情报、舆情风险和市场动态的多源采集与分析平台。

## 快速部署：服务器 IP + 15179 端口

默认部署不要求域名，启动后通过 `http://服务器IP:15179` 访问。

### 服务器准备

- Linux 服务器，建议 Ubuntu 22.04/24.04
- Docker Engine 和 Docker Compose Plugin（支持 `docker compose`）
- 防火墙放行 TCP `15179`
- 可选：AI 服务 API Key；不配置时仍可使用非 AI 的基础功能

宿主机不需要单独安装 Python、Node.js、Nginx 或 Playwright，相关依赖在 Docker 构建阶段安装。

### 克隆并启动

```bash
git clone https://github.com/davidwei07chat/aiyx-data-inteli-standalone.git
cd aiyx-data-inteli-standalone
cp .env.example .env
```

如需 AI 报告，在 `.env` 中填写 `AI_API_KEY`，并按需调整 `AI_API_BASE`、`AI_MODEL`。管理员账号不需要写入 `.env`，也不需要生成 Caddy 密码哈希。

启动服务：

```bash
docker compose up -d --build
docker compose ps
```

浏览器访问 `http://服务器IP:15179`。**首次访问**会进入管理员初始化页面，输入管理员账号、邮箱和密码；密码至少 10 位，且必须同时包含英文字母和数字。提交完成后页面会要求用刚创建的管理员账号和密码登录。以后访问直接进入登录页。初始化信息保存在持久化数据卷中，容器重启或重新构建不会要求再次初始化。

服务器本机也可以访问 `http://127.0.0.1:15179`。

管理员登录后，后台配置中心位于 `http://服务器IP:15179/admin/`；前端情报页面位于根路径 `/`。后台接口统一通过 `/api/` 访问。

### 管理员账户说明

- 首次管理员只能初始化一次；初始化接口不会开放创建第二个管理员的入口。
- 密码使用带随机盐的 PBKDF2 哈希保存，不以明文写入数据库。
- 登录使用 HttpOnly 会话 Cookie；退出或会话过期后需重新登录。
- 管理员数据库与业务数据位于同一个持久化 Docker 数据卷。请备份数据卷；删除数据卷会同时删除管理员账户和业务数据。

## 持久化与备份

默认 Compose 持久化业务数据库、运行数据和管理员认证数据：

- 应用数据卷：`aiyx_data_inteli_data`
- Caddy 数据和配置卷：`aiyx_data_inteli_caddy_data`、`aiyx_data_inteli_caddy_config`
- 项目配置目录：服务器目录下的 `config/`
- 社媒 JSON 导入目录：`data/social-intel/`

停止服务不会删除数据：

```bash
docker compose down
```

备份应用数据卷：

```bash
docker run --rm \
  -v aiyx-data-inteli_aiyx_data_inteli_data:/data \
  -v "$PWD:/backup" \
  alpine tar czf /backup/aiyx-data-$(date +%F).tgz -C /data .
```

不要运行 `docker compose down -v`，除非确认要删除持久化数据。

## 域名 HTTPS 模式

如需正式域名 HTTPS，将 `.env` 中 `APP_DOMAIN` 设置为域名，例如 `intel.example.com`，并填写 `ACME_EMAIL`，然后执行：

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

域名 A/AAAA 记录需解析到服务器，防火墙需放行 TCP `80` 和 `443`。Caddy 会自动申请和续期证书。首次管理员初始化流程与 IP 模式相同。

## 日常运维

```bash
docker compose logs -f
docker compose restart
docker compose up -d --build
docker compose ps
```

不要将 `.env`、`config/.env`、数据库、日志或真实 API Key 提交到 Git。
