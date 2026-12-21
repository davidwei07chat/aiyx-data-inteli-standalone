# AiYX Data Inteli Standalone 技术开发文档 / Technical Development Document

## 0. 文档说明 / Document Notes

本文档用于记录 `aiyx-data-inteli-standalone` 当前独立仓库的技术开发现状、部署方式、端口与路径、目录结构、API、数据模型、功能模块以及已完成能力。  
文档写法参考 `docs/202607142102_aiyx-data-inteli_技术文档_项目复盘整合_V1.0.md` 的组织方式，但内容完全以当前独立项目为准。

本文档对应的产品与商业主线文档是 `docs/202607131600_AiYX_COMPLETE_FUSION.md`。该文档定义产品定位、三行业 MVP、商业化路径、事件情报模块和价值闭环；本文档负责说明当前程序如何落地、部署、联调、验收和继续开发。

整理原则：
1. 以当前仓库 `D:/Docker/202607132101-aiyx-data-inteli-standalone` 的真实代码和运行路径为准。
2. 以当前可访问端口、API 路径、Docker Compose、前后端目录和数据库文件为准。
3. 记录当前已上线/已部署/已开发功能，同时明确当前尚未完成的商业化能力边界。
4. 所有路径、容器名、端口、接口名必须能够直接用于排查、联调和维护。

---

## 1. 元数据 / Metadata

### 1.1 创建记录 / Creation Record

- **文档名称 / Document Name**: `202608061853_aiyx-data-inteli-standalone_技术开发文档_V1.0.md`
- **创建日期 / Creation Date**: 2026-08-06
- **创建时间 / Creation Time**: 18:53
- **项目根目录 / Project Root**: `D:/Docker/202607132101-aiyx-data-inteli-standalone`
- **当前前端地址 / Frontend URL**: `http://127.0.0.1:15179/`
- **当前后端地址 / Backend URL**: `http://127.0.0.1:18088/`
- **生产入口 / Production Gateway**: `http://127.0.0.1/` 或绑定域名后的 `https://<domain>/`
- **对应产品方案 / Product Blueprint**: `docs/202607131600_AiYX_COMPLETE_FUSION.md`
- **参考文档 / Reference Document**: `docs/202607142102_aiyx-data-inteli_技术文档_项目复盘整合_V1.0.md`

### 1.2 当前更新说明 / Current Update Notes

- 当前项目已从旧 `AYX Growth Intel` 单页面配置中心体系，演进为独立的前后端 + Docker Compose 项目。
- 当前仓库包含独立前端、后端、爬虫、生产网关、配置文件、测试与数据文件。
- 当前代码仍以 `ayx_growth_intel` 作为 Python 包名，但项目定位已对齐 `AiYX Data Inteli Standalone`。
- 后端配置中心已新增云端 PostgreSQL 连接档案能力，支持 Supabase 和通用 PostgreSQL 服务的参数录入、脱敏展示、保存与连通性测试；当前业务运行主库仍为 SQLite。

---

## 2. 系统定位与开发目标 / Positioning & Goals

### 2.1 当前定位

AiYX Data Inteli Standalone 是一个面向行业情报、舆情风险和市场动态的多源采集与分析平台。  
当前实现重点是：

- 采集公共信息和授权信息。
- 标准化文章、评论和指标数据。
- 基于关键词、风险词和热度做基础分析。
- 生成日报与摘要。
- 提供可视化前端和后端配置中心。
- 支持 Docker 独立部署与生产部署。

### 2.2 当前目标

当前开发目标不是通用社交媒体大平台，而是一个可运行、可配置、可分析、可部署的情报工作台，支持：

- 多源采集
- 公开信息分析
- 风险判断
- 热点聚合
- 报告生成
- 后端可视化配置
- 生产环境部署

### 2.3 当前产品边界

当前已经完成事件情报第一版闭环：系统会在采集与评分后按核心词/标题聚合事件，记录风险、阶段、趋势、证据文章和建议，并支持标记“已复盘”或恢复跟踪。以下仍属于后续商业化能力：

- 品牌项目管理
- 用户动机与购买阻力深度分析
- 竞品深度对标
- 行动指标与客户复盘管理
- 美妆、餐饮、文旅行业专用模板
- 多租户、权限、订阅和支付

---

## 3. 技术栈与运行环境 / Tech Stack & Runtime

| 层级 / Layer | 技术 / Technology | 说明 / Notes |
| :--- | :--- | :--- |
| 前端 | React 19, TypeScript 5.8, Vite 5, lucide-react | 单页工作台 + 配置中心 |
| 后端 | Python, FastAPI, Uvicorn | API、配置中心、采集触发、报告生成 |
| 采集 | Python Requests / 内置采集器 / 外部 Crawler | RSS、热榜、网页、社媒导入 |
| 存储 | SQLite + PostgreSQL 连接档案 | 当前运行主库为 `data/ayx_growth_intel.db`；配置中心可保存并测试 Supabase 或其他 PostgreSQL 连接，不会自动切换运行存储 |
| 配置 | YAML, TXT, `.env` | `config/` 目录统一管理 |
| 部署 | Docker Compose | 开发环境与生产环境均可独立部署 |
| 测试 | pytest | 后端与爬虫测试已可运行 |

### 3.1 当前运行环境

- Python 运行于后端容器内。
- 前端由 Vite 构建后通过 Nginx/Caddy 容器提供。
- Docker Compose 用于本地开发和生产部署。
- 生产模式下，外部只暴露 80/443，内部服务通过容器网络互联。

---

## 4. 系统架构 / System Architecture

```mermaid
graph TD
    A["RSS / 热榜 / 网页 / 授权导入"] --> B["Collectors"]
    B --> C["CollectionPipeline"]
    C --> D["SQLite Repository"]
    D --> E["FastAPI Web APIs"]
    E --> F["React 情报工作台"]
    E --> G["后端可视化配置中心"]
    H["config/*.yaml / *.txt"] --> B
    H --> E
    I["config/.env"] --> J["AI Runtime"]
    J --> E
    K["可选：Supabase / PostgreSQL"] -. "连接档案与测试；未接管运行" .-> E
```

### 4.1 核心职责分层

- **采集层**: RSS、热榜、网页公开信息、社媒 JSON 导入。
- **处理层**: Pipeline、去重、归一化、评分、报告生成。
- **存储层**: SQLite 持久化文章、评论、指标、报告和作业。
- **服务层**: FastAPI API、配置中心、AI 接入、采集触发。
- **展示层**: React 情报工作台、文章列表、热词云、报告面板、配置中心。

### 4.2 当前代码包结构

- `backend/ayx_growth_intel/api/main.py`: 主 API、配置接口、采集触发、日报接口、AI 接口
- `backend/ayx_growth_intel/api/config_center_view.py`: 后端可视化配置中心 HTML/CSS/JS
- `backend/ayx_growth_intel/config.py`: 配置加载与路径解析
- `backend/ayx_growth_intel/storage.py`: SQLite schema 与仓储接口
- `backend/ayx_growth_intel/pipeline.py`: 采集执行流水线
- `backend/ayx_growth_intel/collectors/`: 各类采集器
- `backend/ayx_growth_intel/analysis/`: 风险评分与日报生成
- `frontend/src/main.tsx`: 前端主界面
- `frontend/src/styles/app.css`: 前端样式

---

## 5. 页面布局与交互 / Pages, Layout & UI

### 5.1 前端情报工作台

访问地址：`http://127.0.0.1:15179/`

主要区域：

1. **顶部栏**  
   显示产品名、刷新、配置中心、同步生成等入口。

2. **运行流程区**  
   展示采集、关键词匹配、舆情分析、报告生成流程。

3. **筛选区**  
   提供按行业、平台、关键词的视角切换。

4. **内容列表区**  
   展示文章标题、来源、热度、风险、摘要、阅读/评论/转发等信息。

5. **详情区**  
   显示选中文章的正文、关系关键词、情绪、热度和原文链接。

6. **热词云区**  
   交互式展示当前热点词、热度、来源、行业和样例标题。

7. **配置入口区**  
   允许跳转后端配置中心进行运行参数调整。

### 5.2 后端配置中心

访问地址：`http://127.0.0.1:18088/`

功能定位：

- 管理 `config/` 下的配置文件。
- 编辑 `sources.yaml`、`frequency_words.txt`、`timeline.yaml`、`ai_models.yaml` 等。
- 管理运行配置、AI 模型、AI 角色、密钥和联通性。
- 管理可选云端 PostgreSQL 连接档案，并测试 Supabase 或其他 PostgreSQL 兼容服务的连通性。
- 提供保存、应用、刷新与采集触发能力。

右侧“配置功能”区域以运行与基础设施参数为主；关键词配置、数据源与标签不在该区域重复展示，仍由左侧配置文件及编辑区统一管理。

### 5.3 视觉与交互原则

- 明亮主题，低噪音布局。
- 首屏优先展示关键指标与最新内容。
- 详情区域自动换行，避免横向滚动。
- 标签区、详情区和配置区保持紧凑。
- 按钮和图标强调业务含义。

---

## 6. 功能模块 / Functional Modules

### 6.1 数据源与标签

当前 `config/sources.yaml` 已配置多类数据源，主要包括：

- `hotlist` 热榜源
- `rss` RSS 源
- `social_intel` 社媒导入源

字段说明：

| 字段 | 说明 |
| :--- | :--- |
| `id` | 数据源唯一标识 |
| `name` | 页面展示名称 |
| `type` | 数据源类型 |
| `platform` | 平台/分类 |
| `url` | RSS 或网页地址 |
| `tags` | 业务标签 |
| `max_items` | 单次最大抓取量 |
| `enabled` | 是否启用 |
| `show_frontend` | 是否在前端展示 |

### 6.2 内容详情与关系提取

前端会从标题和正文中提取：

- 地点
- 品牌
- 人物
- 关键词命中
- 正负面情绪
- 热度

用于详情卡片高亮和关系面板展示。

### 6.3 采集、分析与报告

主流程：

1. 前端点击同步并生成。
2. 调用 `/collect/run-all` 采集启用源。
3. 调用 `/reports/daily` 生成日报。
4. 刷新 `/overview` 和 `/articles`。

分析逻辑：

- 风险评分来自 `backend/ayx_growth_intel/analysis/scorer.py`
- 热度支持 `read / like / comment / share` 组合
- AI 报告生成器支持结构化 JSON Schema 输出
- 默认在无 API Key 时回退到规则报告

### 6.4 事件情报第一版

采集任务结束后自动刷新事件索引，当前实现覆盖：

- `预警`：高风险或高热度事件进入预警状态。
- `跟踪`：多篇内容或多来源聚合的事件进入跟踪阶段。
- `监控`：单条或低风险内容保持监控。
- `趋势`：根据事件文章数和热度给出“上升/观察”信号。
- `证据`：事件关联原始文章 URL、文章数量和来源数量。
- `建议`：输出来源核验、继续观察、跨部门确认等可执行建议草案。
- `复盘`：前端可将事件标记为 `resolved`，也可恢复为 `monitoring`。

事件索引使用 SQLite 的 `intelligence_events` 和 `intelligence_event_articles` 表；当前是可解释的规则聚合，不代表 AI 预测。

### 6.5 配置中心编辑

支持的配置文件包括：

- `config.yaml`
- `sources.yaml`
- `frequency_words.txt`
- `timeline.yaml`
- `ai_analysis_prompt.txt`
- `ai_translation_prompt.txt`
- `ai_models.yaml`
- `industry_packs.yaml`
- `skills.yaml`

当前后端配置中心支持：

- 查看配置文件
- 编辑并保存
- 应用到运行时
- 管理 AI Provider
- 检测模型连通性
- 保存 AI 运行参数
- 保存云端 PostgreSQL 连接档案
- 测试云端 PostgreSQL 连通性

### 6.6 云端 PostgreSQL 连接档案

配置中心在大模型配置下方提供“云端 PostgreSQL 配置”区块，面向未来商业化部署准备连接参数，兼容两种服务商类型：

- `Supabase`：可填写 Supabase 提供的 PostgreSQL 连接串，或填写 Pooler/Direct Connection 的拆分参数。
- `其他 PostgreSQL 服务`：可用于 Neon、AWS RDS、阿里云 RDS、腾讯云 PostgreSQL 或客户自建 PostgreSQL。

可配置字段如下：

| 字段 | 环境变量 | 说明 |
| :--- | :--- | :--- |
| 服务商 | `DATABASE_PROVIDER` | `supabase` 或 `custom` |
| 完整连接串 | `DATABASE_URL` | `postgresql://` 或 `postgres://` 格式；优先用于测试和后续接入 |
| 主机、端口、数据库 | `DATABASE_HOST`、`DATABASE_PORT`、`DATABASE_NAME` | 使用拆分参数时填写 |
| 用户名、密码 | `DATABASE_USERNAME`、连接串密码 | 密码仅用于本次测试或写入 `config/.env`，页面不回显 |
| SSL 模式 | `DATABASE_SSLMODE` | 默认 `require`，适用于多数托管 PostgreSQL |
| 建议连接池大小 | `DATABASE_POOL_SIZE` | 为后续 PostgreSQL 运行时保留的参数，当前 SQLite 不使用 |

安全与运行边界：

1. 连接档案保存在 `config/.env`，不写入 YAML，也不返回完整密码或完整连接串到浏览器。
2. 页面仅显示脱敏连接串提示；重新加载后需要重新输入密码才能再次测试。
3. “测试连接”通过 `psycopg2` 执行只读 `SELECT current_database(), version()`，不会创建表、写入数据或迁移数据。
4. “保存连接配置”不会调用运行态重载，也不改变 `Repository`、采集、报告和现有 SQLite 数据；连接参数会立即用于后续运行日志镜像，容器重启后仍从 `config/.env` 读取。
5. 当前界面必须明确标记“当前运行数据库：SQLite”。切换至 PostgreSQL 需要独立完成仓储层适配、迁移脚本、数据迁移和回归测试后方可启用。

运行日志与备份：

1. 保存可用 PostgreSQL 连接档案后，新的运行日志会在本地 SQLite 正常落库的基础上，尽力镜像到远端 `aiyx_runtime_logs` 表。镜像失败不会阻塞采集、报告或本地审计日志。
2. 数据库配置位于后端配置中心的频率词编辑面板位置，标题为“数据库配置”；标题右侧的灯泡与数据源连接灯一致，显示未验证、验证中、可用或失败状态。
3. “备份数据”生成 `data/backups/aiyx-data-inteli-backup-YYYYMMDD-HHMMSS.zip`，包含 SQLite 主库、非敏感配置文件和可选云端运行日志导出。`.env` 不纳入备份，避免把数据库密码和 AI 密钥写入可分发压缩包。
4. 备份成功后，界面会显示成功状态、备份文件名、保存路径和已包含的内容；若远端日志导出失败，SQLite 与配置备份仍可完成并显示提示。

### 6.5 行业配置

当前 `config/industry_packs.yaml` 主要聚焦大消费行业语义边界，包含：

- 美妆护肤
- 食品饮料
- 宠物消费

用于分析主题、决策场景与关键词边界定义。

---

## 7. AI 配置与双运行时 / AI Configuration & Dual Runtime

### 7.1 AI 配置方式

当前支持：

- `config/ai_models.yaml` 管理 Provider 和模型
- `config/.env` 管理 API Key 与运行时变量
- `config/sources.yaml` 中保留旧兼容字段 `ai_report`

### 7.2 双 AI 角色

当前后端暴露两套角色配置：

| 角色 | 变量前缀 | 用途 |
| :--- | :--- | :--- |
| 后端 AI | `AI_BACKEND_*` | 采集/分析/日报生成 |
| 前端 AI | `AI_FRONTEND_*` | 前端交互和配置中心辅助 |

支持：

- 同 Provider 不同模型
- 不同 Provider 不同模型
- API Base、模型、超时、密钥独立配置

---

## 8. Web API / Web APIs

### 8.1 当前主要接口

| 路径 | 方法 | 用途 |
| :--- | :--- | :--- |
| `/` | GET | 返回后端可视化配置中心 HTML |
| `/api` | GET | 后端服务信息 |
| `/health` | GET | 健康检查 |
| `/settings/runtime` | GET | 运行态配置 |
| `/settings/config` | GET/POST | 配置中心主配置读写 |
| `/config-files` | GET | 配置文件清单 |
| `/api/load` | GET | 读取指定配置文件 |
| `/api/save` | POST | 保存指定配置文件 |
| `/api/profiles/list` | GET | 配置方案列表 |
| `/api/profiles/load` | GET | 读取配置方案 |
| `/api/profiles/save` | POST | 保存配置方案 |
| `/api/refresh` | POST | 刷新运行时并执行全量采集分析 |
| `/api/check_ai_connection` | POST | 检测 AI 连通性 |
| `/api/get_ai_models` | GET/POST | 获取模型列表 |
| `/api/ai-providers` | GET/POST | 管理 AI Provider |
| `/api/ai-settings` | POST | 保存 AI 运行参数 |
| `/api/cloud-database-settings` | GET/POST | 读取或保存可选云端 PostgreSQL 连接档案；不切换当前 SQLite 运行库 |
| `/api/check-cloud-database` | POST | 测试 PostgreSQL/Supabase 连通性；不保存参数、不写入业务数据 |
| `/api/database-backup` | POST | 创建 SQLite、非敏感配置与可选云端运行日志的 ZIP 备份，并返回文件名与保存路径 |
| `/api/report/latest_summary` | GET | 获取最新报告摘要 |
| `/api/web/terminal` | GET | Web 终端占位 |
| `/overview` | GET | 首页概览 |
| `/articles` | GET | 文章列表 |
| `/api/hot-words` | GET | 热词云数据 |
| `/collect/run` | POST | 单任务采集 |
| `/collect/run-all` | POST | 全源采集 |
| `/collect/status` | GET | 采集任务状态 |
| `/reports/daily` | POST | 生成日报 |

### 8.2 接口特点

- 配置接口与运行接口分离。
- 报告接口支持关键词、行业和时间窗口参数。
- 采集接口支持单源和全源执行。
- AI 连通性和模型列表可动态探测。

---

## 9. 配置文件与路径 / Config Files & Paths

| 文件 / 目录 | 用途 |
| :--- | :--- |
| `config/config.yaml` | 主配置 |
| `config/sources.yaml` | 数据源与运行配置 |
| `config/frequency_words.txt` | 频率词与过滤词 |
| `config/timeline.yaml` | 时间线配置 |
| `config/ai_analysis_prompt.txt` | AI 分析提示词 |
| `config/ai_translation_prompt.txt` | AI 翻译提示词 |
| `config/ai_models.yaml` | Provider 与模型配置 |
| `config/industry_packs.yaml` | 行业包 |
| `config/skills.yaml` | 技能配置 |
| `config/.env` | AI 密钥、云端 PostgreSQL 连接档案等运行时敏感变量；不得提交到 Git |
| `config/.env` | 运行密钥与 AI 参数 |
| `config/defaults/*` | 默认配置备份 |
| `config/profiles/*` | 配置方案快照 |
| `data/ayx_growth_intel.db` | SQLite 主库 |
| `data/social-intel/` | 社媒导入数据 |

---

## 10. 数据模型 / Data Model

### 10.1 主要对象

#### Article

- `source_id`
- `platform`
- `title`
- `url`
- `summary`
- `content`
- `author`
- `published_at`
- `content_status`
- `raw`

#### Comment

- `article_url`
- `platform`
- `author`
- `content`
- `published_at`
- `like_count`
- `raw`

#### Metric

- `article_url`
- `platform`
- `read_count`
- `like_count`
- `comment_count`
- `share_count`
- `collected_at`

#### CollectionBatch

- `articles`
- `comments`
- `metrics`

### 10.2 SQLite 表

当前仓库初始化的核心表包括：

- `sources`
- `articles`
- `comments`
- `metrics`
- `content_chunks`
- `crawl_jobs`
- `report_runs`

---

## 11. 部署方案 / Deployment

### 11.1 开发环境

开发模式使用 `docker-compose.yml`：

- 后端容器：`aiyx-data-inteli-backend`
- 前端容器：`aiyx-data-inteli-frontend`
- 前端地址：`http://127.0.0.1:15179/`
- 后端地址：`http://127.0.0.1:18088/`

关键挂载：

- `./config:/app/config`
- `aiyx_data_inteli_data:/app/data`
- `D:/Docker/202606100809-ayx-growth-intel/output/news:/app/legacy/news:ro`

### 11.2 生产环境

生产模式使用 `docker-compose.prod.yml`：

- `gateway`：Caddy 网关，暴露 `80/443`
- `backend`：后端服务，内部 `8088`
- `crawler`：抓取服务，内部 `11235`
- `scheduler`：定时执行采集

生产环境要求：

- 域名已解析到服务器
- 可用 AI API Key
- `.env` 已配置
- 如使用云端 PostgreSQL：仅保存连接档案后仍由 SQLite 运行；正式切库前不得将其作为生产主库依赖
- 80/443 端口可访问

### 11.3 当前生产部署入口

生产部署通过 Caddy 网关对外提供 HTTPS，并将前端、后端、爬虫和定时任务组合为一套可独立部署栈。

---

## 12. 当前项目结构树 / Project Structure Tree

```text
/202607132101-aiyx-data-inteli-standalone
├── backend/
│   ├── ayx_growth_intel/
│   │   ├── api/
│   │   │   ├── main.py
│   │   │   └── config_center_view.py
│   │   ├── analysis/
│   │   ├── collectors/
│   │   ├── knowledge/
│   │   ├── config.py
│   │   ├── models.py
│   │   ├── pipeline.py
│   │   └── storage.py
│   ├── requirements.txt
│   └── tests/
├── crawler/
│   ├── app.py
│   ├── requirements.txt
│   └── tests/
├── config/
│   ├── config.yaml
│   ├── sources.yaml
│   ├── frequency_words.txt
│   ├── timeline.yaml
│   ├── ai_analysis_prompt.txt
│   ├── ai_translation_prompt.txt
│   ├── ai_models.yaml
│   ├── industry_packs.yaml
│   ├── skills.yaml
│   ├── .env
│   ├── defaults/
│   └── profiles/
├── data/
│   └── ayx_growth_intel.db
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── Dockerfile.crawler
│   ├── Dockerfile.gateway
│   ├── Caddyfile
│   └── nginx.conf
├── docs/
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   └── styles/app.css
│   ├── package.json
│   └── vite.config.ts
├── scripts/
├── docker-compose.yml
├── docker-compose.prod.yml
├── pyproject.toml
└── README.md
```

---

## 13. 已完成能力与当前状态 / Implemented Features & Status

### 13.1 已完成

- 前端单页工作台
- 后端可视化配置中心
- 多源采集框架
- RSS 热榜网页抓取
- 社媒导入骨架
- SQLite 持久化
- 风险评分
- 热词云
- 日报生成
- AI 报告结构化输出
- AI 回退报告
- 配置文件读写
- 配置方案读写
- 采集状态查询
- Docker 开发部署
- Docker 生产部署
- 后端/前端测试基础

### 13.2 当前可运行内容

- 首页能浏览文章和风险信号
- 能切换行业、平台、关键词视角
- 能打开详情、原文和关系关键词
- 能查看热词云
- 能编辑配置并保存
- 能触发全量采集并生成日报
- 能检测 AI 连接和模型列表

### 13.3 当前测试状态

当前后端与爬虫测试已通过，最近一次结果：

- `20 passed`

前端构建已通过：

- `npm run build`

---

## 14. 当前问题与局限 / Known Gaps

### 14.1 产品层局限

- 仍偏通用情报工作台。
- 缺少品牌项目化抽象。
- 缺少三行业模板化交付。
- 缺少事件生命周期模块。
- 缺少行动闭环和复盘闭环。

### 14.2 商业化局限

- 缺少客户项目管理。
- 缺少品牌档案和竞品档案。
- 缺少报告交付模板体系。
- 缺少试点客户价值记录。
- 缺少多租户与完整权限体系。

### 14.3 体验层局限

- 当前前端仍是单工作台形态。
- 复杂事件管理、品牌调研和专题分析还未独立成模块。

---

## 15. 开发与维护建议 / Development Suggestions

1. 优先做三行业模板化。
2. 把事件库、品牌库、竞品库、用户分析库拆成明确模块。
3. 为西贝、亚丁等典型事件补样例数据和复盘模板。
4. 给报告增加“建议 -> 采纳 -> 复盘”闭环字段。
5. 逐步把当前通用情报工作台升级为行业事件情报平台。

---

## 16. 交付级技术验收清单 / Delivery Acceptance Checklist

本节用于把当前项目从“能运行”提升到“可交付、可排查、可复用”的技术口径。后续对照 `docs/202607131600_AiYX_COMPLETE_FUSION.md` 做商业化功能时，应优先保持本节口径同步。

### 16.1 文档对应关系

| 文档 | 职责 | 使用场景 |
| :--- | :--- | :--- |
| `docs/202607131600_AiYX_COMPLETE_FUSION.md` | 产品、商业、行业方案、舆情事件模块、三行业落地逻辑 | 判断“为什么做、卖给谁、交付什么价值” |
| `docs/202608061853_aiyx-data-inteli-standalone_技术开发文档_V1.0.md` | 技术架构、部署端口、目录路径、API、数据模型、当前功能和验收 | 判断“现在实现到哪里、怎么部署、怎么联调、怎么继续开发” |

### 16.2 服务、端口与路径矩阵

| 服务 | 当前实现 | 本地/宿主访问 | 容器内端口 | 关键路径 |
| :--- | :--- | :--- | :--- | :--- |
| Frontend | React + Vite 静态前端 | `http://127.0.0.1:15179/` | `80` | `frontend/` |
| Backend API | FastAPI 后端 | `http://127.0.0.1:18088/` | `8088` | `backend/ayx_growth_intel/api/main.py` |
| Crawler | FastAPI 爬虫服务 | 生产 Compose 内部访问 | `11235` | `crawler/app.py` |
| Gateway | Nginx 生产网关 | `80` / `443` | `80` / `443` | `nginx/`、`docker-compose.prod.yml` |
| SQLite | 本地数据存储 | 文件访问 | 不适用 | `data/ayx_growth_intel.db` |
| 云端 PostgreSQL | 可选连接档案与连通性测试 | 由 `config/.env` 提供连接参数 | 由服务商决定 | Supabase、托管 PostgreSQL 或客户自建 PostgreSQL；当前不承载业务运行 |

### 16.3 当前 API 交付范围

| 类型 | 接口 | 当前作用 | 验收方式 |
| :--- | :--- | :--- | :--- |
| 健康检查 | `GET /health` | 确认后端服务可用 | 返回健康状态 |
| 运行配置 | `GET /settings/runtime` | 查看当前运行配置 | 前端配置面板可读取 |
| 配置读写 | `GET /api/load`、`POST /api/save` | 加载和保存业务配置 | 保存后刷新仍可读取 |
| Profile | `/api/profiles/list`、`/api/profiles/load`、`/api/profiles/save` | 管理采集/分析配置档案 | 能列出、读取、保存 |
| 数据刷新 | `POST /api/refresh` | 刷新当前工作台数据 | 前端数据重新加载 |
| 采集任务 | `POST /collect/run`、`POST /collect/run-all`、`GET /collect/status` | 触发单源或全量采集并查看状态 | 任务有返回且状态可查询 |
| AI 连通性 | `/api/check_ai_connection`、`/api/get_ai_models`、`/api/ai-providers`、`/api/ai-settings` | 检查 AI 配置、模型和服务商 | 配置正确时返回模型或连接结果 |
| 云端数据库 | `GET/POST /api/cloud-database-settings`、`POST /api/check-cloud-database` | 保存脱敏 PostgreSQL 连接档案并测试连接；不切换存储实现 | 保存后页面只显示脱敏信息；测试成功时返回数据库名、服务版本和延迟 |
| 报告 | `GET /reports/daily`、`GET /api/report/latest_summary` | 生成/读取日报摘要 | 前端能展示日报结果 |
| 工作台数据 | `GET /overview`、`GET /articles`、`GET /api/hot-words` | 展示总览、证据流和热词 | 页面列表和图表有数据 |
| 事件情报 | `GET /events`、`POST /events/{id}/status` | 查看预警/跟踪事件并标记复盘状态 | 采集后事件面板可见，状态可闭环 |

### 16.4 当前功能状态对照

| 产品能力 | 当前程序状态 | 与融合文档的关系 |
| :--- | :--- | :--- |
| 多源公开信息采集 | 已有基础能力 | 支撑三行业事件情报的数据入口 |
| 文章、评论、指标入库 | 已有 SQLite 表结构 | 支撑证据链、报告和热词分析 |
| 情报工作台 | 已有单页前端 | 可演示 MVP，但还不是完整行业产品形态 |
| 热词云与证据流 | 已有前端展示 | 支撑舆情趋势、品牌反馈、问题识别 |
| 日报生成 | 已有接口和前端入口 | 可作为早期交付报告底座 |
| AI 配置与模型检测 | 已有配置中心能力 | 支撑摘要、分析和报告生成 |
| 云端 PostgreSQL 连接档案 | 已完成 Supabase/通用 PostgreSQL 的配置保存与连接测试；当前运行仍为 SQLite | 为商业化自部署预留基础设施入口，不能宣称已完成 PostgreSQL 主存储迁移 |
| 舆情事件生命周期 | 已完成第一版：预警、跟踪、监控、趋势、证据、建议、复盘状态 | 已开始落地融合文档要求，仍需增强事件详情、各方反应和时间线 |
| 三行业模板 | 未产品化 | 需要补美妆、餐饮、文旅模板 |
| 品牌库/竞品库/用户分析库 | 未独立成库 | 商业化付费版本的重点 |
| 行动建议与复盘闭环 | 已有事件建议草案和 resolved/monitoring 状态；尚未记录负责人、指标和实际结果 | 下一阶段决定客户是否愿意持续付费 |

### 16.5 开发环境交付步骤

1. 确认位于项目根目录：`D:/Docker/202607132101-aiyx-data-inteli-standalone`。
2. 安装前端依赖并构建：进入 `frontend/` 后执行 `npm install`、`npm run build`。
3. 安装后端依赖并测试：按项目 Python 环境执行 `python -m pytest backend/tests crawler/tests -q`。
4. 启动开发或容器环境：按 `docker-compose.yml` 启动后访问 `http://127.0.0.1:15179/`。
5. 打开后端健康检查：访问 `http://127.0.0.1:18088/health`。
6. 在后端配置中心验证 AI 配置、模型列表、云端 PostgreSQL 连接档案、采集配置和日报入口。

### 16.6 生产环境交付步骤

1. 准备 `.env`、AI API Key、域名和 HTTPS 证书配置。
2. 使用 `docker-compose.prod.yml` 启动 `gateway`、`backend`、`crawler`、`scheduler` 等服务。
3. 确认网关 `80` / `443` 可访问，后端 `8088` 和爬虫 `11235` 保持内部服务优先。
4. 检查 `data/` 是否持久化挂载，避免容器重建导致数据丢失。
5. 检查 `scheduler` 是否按计划触发 `/collect/run-all`。
6. 完成一次采集、一次日报生成、一次前端查看，作为上线验收闭环。

### 16.7 最小上线验收标准

- 前端首页可打开，无明显白屏、溢出或接口报错。
- `/health` 正常返回。
- 配置中心可读取、保存、刷新配置。
- 至少一个数据源能完成采集并入库。
- `/overview`、`/articles`、`/api/hot-words` 能返回可展示数据。
- 日报接口可生成结果，并能在前端查看。
- AI 配置错误时有可理解的失败提示，配置正确时能检测模型或连接。
- 云端 PostgreSQL 区块可保存 Supabase 或通用 PostgreSQL 参数，页面不会泄露密码或完整连接串；连接测试不会改变现有 SQLite 数据。
- Docker 重启后核心配置和数据库文件不丢失。

### 16.8 后续开发优先级

1. 将 SQLite 仓储适配为可切换的 PostgreSQL 存储实现，增加版本化迁移、SQLite 数据导入、备份恢复与完整回归测试；完成前维持 SQLite 为默认运行库。
2. 把“舆情事件生命周期”做成独立数据结构和页面入口。
3. 再把美妆、餐饮、文旅三行业模板接入采集词、指标、报告格式和建议口径。
4. 然后补品牌库、竞品库、用户分析库。
5. 最后做多租户、权限、客户项目管理和付费交付流程。

---

## 17. 总结 / Conclusion

当前 `aiyx-data-inteli-standalone` 已完成一套可独立运行的前后端情报工作台基础能力，具备：

- 多源采集
- 基础分析
- 日报生成
- 配置中心
- 前后端联动
- Docker 独立部署

下一阶段的核心，不是继续堆采集源，而是把现有能力收敛成：

> 面向美妆、餐饮、文旅三行业的事件情报与经营建议平台。

这份文档可作为后续开发、部署、排错和商业化落地的统一技术基线。
