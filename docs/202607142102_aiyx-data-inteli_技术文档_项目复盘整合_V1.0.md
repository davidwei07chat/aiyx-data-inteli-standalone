# AiYX Data Inteli 项目复盘整合技术文档 / Consolidated Retrospective & Technical Manual

## 0. 文档说明 / Document Notes

本文档是 `aiyx-data-inteli` 独立项目的复盘整合技术文档，参考 `docs/202606191158_技术文档_项目复盘整合_V1.0.md` 的章节结构，统一记录当前页面排版、视觉风格、功能、内容、路径、接口、配置文件、部署方式和近期问题修复结果。

整合原则：

1. 以当前项目 `D:/Docker/202607132101-aiyx-data-inteli-standalone` 的实际代码和运行路径为准。
2. 保留从 `AYX Growth Intel 可视化配置中心` 迁移来的功能边界，但按 `AiYX Data Inteli` 的前后端技术栈重新描述。
3. 明确前端情报舱、后端可视化配置中心、数据源、标签、关键词、时间线、大模型配置与密钥隔离的职责边界。
4. 所有接口、路径、文件名和容器名必须可直接用于排查、联调和后续维护。

## 1. 元数据 / Metadata

### 1.1 创建记录 / Creation Record

- **整合日期 / Consolidation Date**: 2026-07-14
- **整合时间 / Consolidation Time**: 21:02
- **项目根目录 / Project Root**: `D:/Docker/202607132101-aiyx-data-inteli-standalone`
- **输出路径 / Output Path**: `docs/202607142102_aiyx-data-inteli_技术文档_项目复盘整合_V1.0.md`
- **参考文档 / Reference Document**: `docs/202606191158_技术文档_项目复盘整合_V1.0.md`
- **当前前端入口 / Frontend URL**: `http://127.0.0.1:15179/`
- **当前后端入口 / Backend URL**: `http://127.0.0.1:18088/`

### 1.2 历史更新与本轮整合 / Historical Update Timeline

- **2026-07-13**: 创建 `aiyx-data-inteli-standalone` 独立 Docker 项目，前端、后端、数据卷和配置目录与旧容器解耦。
- **2026-07-14 早期**: 迁移 `202606100809-ayx-growth-intel` 中的数据源、标签、RSS、热榜和配置文件到当前 `config/` 目录。
- **2026-07-14 中期**: 前端情报舱补齐平台筛选、行业标签筛选、数据源固定标签、内容详情关系关键词、阅读/评论/转发指标和原文入口布局。
- **2026-07-14 后期**: 后端根路径 `/` 改为完整可视化配置中心，前端“配置中心”按钮直接跳转后端，不再弹出旧版数据源与标签弹窗。
- **2026-07-14 后期**: 后端配置中心补齐主要文件编辑、默认配置加载、方案保存、锁定编辑、频率词编辑、时间线调度、大模型 Provider、双 AI 角色、`.env` API Key 隔离、连接检测、模型列表读取和延迟颜色显示。
- **2026-08-12**: 完成数据源有效性与元数据专项核验，移除不可用 RSS 源；修复验证码内容入库、Hacker News 元数据误作摘要和网页乱码问题，并确认热榜历史回退与 RSS 指标解析的后续整改项。
- **2026-08-12**: 完成频率词运行链路修复：频率词配置从“仅可编辑文本”升级为采集评分、历史文章重算、文章标签写入和前端分组筛选共用的规则来源。

## 2. 系统定位与核心能力 / System Positioning & Capabilities

AiYX Data Inteli 是面向大消费、财经、科技和公共热点的多源商业情报系统。项目通过 RSS、热榜、网页采集和授权导入数据生成统一文章库，再通过关键词、行业标签、平台标签、风险等级、情绪和热度进行筛选、分析与报告生成。

核心能力：

- **多源采集 / Multi-source Collection**: 支持 `hotlist`、`rss`、网页情报采集和社媒授权数据导入。
- **标签体系 / Tag System**: `RSS源`、`热榜` 是数据源自身属性，属于固定标签；数据源业务标签来自 `sources.yaml`，频率词组命中后会将 `@tags:` 写入文章业务标签。两类标签在前端共同用于展示和筛选，但保留各自来源。
- **频率词规则 / Frequency Rules**: 支持全局过滤、正则、必含、命中、排除与组标签；规则由采集评分和历史重算统一执行，不再只是配置中心的展示文本。
- **情报展示 / Intelligence Lens**: 前端提供按业务标签、按平台、按关键词、按频率词组四种筛选视角。
- **内容详情 / Selected Signal**: 详情面板展示来源标签、标题、发布时间、阅读/评论/转发/热度、打开原文、正文内容、内容关键词、后端数据源。
- **关系关键词 / Relation Keywords**: 从标题与正文中提取地点、品牌/关键词、人物，并在正文中用对应颜色高亮。
- **后端配置中心 / Backend Config Center**: 后端根路径承载完整配置中心，管理数据源、关键词、时间线、提示词、Provider、方案和默认配置。
- **双 AI 运行 / Dual AI Runtime**: 后台采集/分析/报告 AI 与前端交互 AI 独立配置，可使用同一 Provider，也可使用不同 Provider、模型、SOUL 和 API Key。

## 3. 技术栈与运行环境 / Tech Stack & Runtime

| 层级 / Layer | 技术 / Technology | 说明 / Notes |
| :--- | :--- | :--- |
| 前端 | React 19, TypeScript 5.8, Vite 5, lucide-react | 情报舱主界面，构建产物由 Nginx 容器服务 |
| 后端 | Python, FastAPI, Uvicorn | API 服务、配置中心 HTML、采集与报告触发 |
| 存储 | SQLite | `data/ayx_growth_intel.db`，保存 sources、articles、comments、metrics、chunks、jobs、reports |
| 配置 | YAML, TXT, `.env` | `config/` 下管理运行配置、数据源、频率词、时间线、提示词、模型 Provider |
| 部署 | Docker Compose | 后端容器 `aiyx-data-inteli-backend`，前端容器 `aiyx-data-inteli-frontend` |
| 前端端口 | `15179:80` | 浏览器访问 `http://127.0.0.1:15179/` |
| 后端端口 | `18088:8088` | 浏览器访问 `http://127.0.0.1:18088/` |

## 4. 系统架构 / System Architecture

```mermaid
graph TD
    A["RSS / 热榜 / 网页 / 授权导入"] --> B["Collectors"]
    B --> C["CollectionPipeline"]
    C --> M["频率词规则匹配 / scorer"]
    H["config/frequency_words.txt"] --> R["FrequencyRules Parser"]
    R --> C
    M --> D["SQLite Repository"]
    D --> E["FastAPI Web APIs"]
    E --> F["React 情报舱"]
    E --> G["后端可视化配置中心 /"]
    K["config/*.yaml / 其他 *.txt"] --> B
    K --> E
    I["config/.env"] --> J["AI Backend / AI Frontend"]
    J --> E
    G --> H
    G --> I
```

### 4.1 核心模块职责 / Core Module Responsibilities

- `backend/ayx_growth_intel/api/main.py`: FastAPI 入口、业务 API、配置读写、AI Provider、模型检测、报告与采集触发。
- `backend/ayx_growth_intel/api/config_center_view.py`: 后端可视化配置中心 HTML、CSS、前端脚本。
- `backend/ayx_growth_intel/config.py`: 读取 `sources.yaml`、`.env` 和运行配置，完成后台 AI 配置优先级合并。
- `backend/ayx_growth_intel/analysis/frequency_rules.py`: 解析 `frequency_words.txt`，执行全局过滤、必含、命中、排除和 `@tags:` 规则。
- `backend/ayx_growth_intel/storage.py`: SQLite schema、文章、指标、评论、频率词命中字段、报告运行记录和概览查询。
- `backend/ayx_growth_intel/pipeline.py`: 采集流程编排；频率词保存后负责对存量文章重算。
- `backend/ayx_growth_intel/collectors/`: RSS、热榜、网页情报、社媒导入采集器。
- `backend/ayx_growth_intel/analysis/`: 风险评分与日报生成。
- `frontend/src/main.tsx`: React 主界面、筛选逻辑、详情面板、关系关键词提取和配置中心跳转。
- `frontend/src/styles/app.css`: 前端情报舱视觉系统、卡片、标签、详情、关系关键词和响应式布局。

## 5. 页面排版、风格与元素 / Page Layout, Visual Style & Elements

### 5.1 前端情报舱页面 / Frontend Intelligence Cockpit

访问路径：`http://127.0.0.1:15179/`

页面结构：

1. **顶部品牌栏**: 显示 `AYX GROWTH INTEL · CONSUMER MARKET RADAR` 与 `大消费经济情报舱`，右侧提供刷新、配置中心、同步并生成按钮。
2. **运行流程区**: 展示数据采集、关键词匹配、舆情分析、报告生成四步流程。
3. **筛选区 / Intelligence Lens**: 四个视角按钮：按业务标签、按平台、按关键词、按频率词组；下方根据当前视角显示对应下拉选择。
4. **内容列表 / Evidence Stream**: 左侧主列表展示文章来源、固定标签、业务标签、命中频率词组、风险、情绪、标题、发布时间、源站互动指标与摘要。
5. **内容详情 / Selected Signal**: 右侧详情卡片展示选中文章的完整信息。
6. **内容关键词 / Relation Panel**: 详情下方展示地点、品牌/关键词、人物、文章热度和正负情绪值。
7. **后端数据源 / Source Ledger**: 以轻量列表展示当前启用数据源及其固定标签和行业标签。

视觉规范：

- 主色：`#1f6bff`，深色按钮：`#0d1c32`，强调色：`#ff5722`。
- 页面使用明亮背景、低阴影、8px 左右圆角、紧凑信息密度。
- 标签使用浅色底和高对比文字，`RSS源`、`热榜` 作为固定数据源属性标签显示。
- 详情正文必须自动换行，只允许纵向滚动，不允许横向阅读。
- 关系关键词在正文中按类别高亮：地点、品牌/关键词、人物使用不同颜色。

### 5.2 后端可视化配置中心页面 / Backend Config Center

访问路径：`http://127.0.0.1:18088/`

入口规则：

- 前端“配置中心”按钮执行 `window.location.href = API_BASE + "/"`。
- 不再弹出前端旧版 `CONFIG CENTER 数据源与标签` 弹窗。
- 后端根路径 `/` 直接返回完整配置中心 HTML。
- 旧的后端 JSON 服务信息移动到 `/api`。

页面结构：

1. **顶部操作栏**: 读取配置、锁定编辑、加载默认、保存方案、复制、保存配置、SAVE & RUN、返回前端。
2. **指标卡片**: 配置文件、数据源、启用源、入库内容、高风险。
3. **左侧主要文件**: 列出 `config.yaml`、`sources.yaml`、`frequency_words.txt`、`timeline.yaml`、提示词、模型 Provider、行业词包、技能配置等。
4. **中间编辑器**: 原始 YAML/TXT 编辑区，支持重新读取、加载默认到当前文件、APPLY 应用同步。
5. **中间智能编辑区**: 根据文件类型显示结构化编辑器，例如频率词编辑、时间线调度、配置模块入口。
6. **右侧配置功能**: 大模型配置、关键词摘要、推送配置、数据源与标签、最新内容预览。

### 5.3 交互元素规范 / UI Element Rules

- 编辑默认锁定，用户必须点击“锁定编辑/解锁编辑”后才允许修改。
- 需要保存运行配置时使用“保存配置”；需要保存后立即触发采集/分析时使用 `SAVE & RUN`。
- 数据源固定标签不可依赖人工输入：`type=rss` 自动对应 `RSS源`，`type=hotlist` 自动对应 `热榜`。
- 大模型 Provider 和 Model 均使用下拉框，不使用卡片式选择。
- 自定义 Provider 在配置框架内展开，不使用浏览器 `prompt()` 或弹窗。
- API Base 右侧刷新图标用于检测连接；Model 右侧刷新图标用于读取可调用模型列表。
- API 延迟在 API Base 下方显示，颜色按延迟从深绿到深红过渡。

## 6. 功能模块 / Functional Modules

### 6.1 数据源与标签 / Sources & Tags

配置文件：`config/sources.yaml`

当前运行配置包含 29 个数据源，其中：

- `type=hotlist`: 11 个。
- `type=rss`: 17 个，其中 16 个启用。
- `type=social_intel`: 1 个，当前未启用。
- 其余兼容类型按 `sources.yaml` 中实际 `type` 字段处理。

数据源字段：

| 字段 / Field | 说明 / Notes |
| :--- | :--- |
| `id` | 数据源唯一 ID |
| `name` | 页面显示名称 |
| `type` | `hotlist`、`rss` 或其他采集类型 |
| `platform` | 平台/分类基础属性 |
| `url` | RSS 或网页采集地址 |
| `tags` | 行业标签与固定标签 |
| `max_items` | 单次最大采集量 |
| `enabled` | 是否启用 |

前端筛选规则：

- 平台下拉来自所有启用数据源，不只来自已入库文章。
- 业务标签下拉由数据源业务标签与文章命中的频率词 `@tags:` 合并产生，不包含 `RSS源`、`热榜` 等固定属性标签。
- 频率词组下拉由 `/settings/runtime.frequency_groups[]` 提供，筛选时严格匹配文章 `matched_frequency_groups`。
- 文章卡片显示数据源名称、数据源标签、命中业务标签和命中频率词组。
- 搜索文本包含标题、摘要、平台、展示标签、命中频率词组、匹配关键词和核心词。

### 6.2 标签规范与约束 / Tag Standards & Constraints

标签是跨配置、采集、存储、接口和前端筛选的统一数据契约，必须按来源分类，禁止用页面文案或临时关键词替代。

| 标签类型 | 唯一来源 | 写入位置 | 用途与约束 |
| :--- | :--- | :--- | :--- |
| 固定属性标签 | 数据源 `type` | 运行时数据源标签 | `type=rss` 自动为 `RSS源`，`type=hotlist` 自动为 `热榜`；禁止人工重复维护或作为业务分类筛选项。 |
| 数据源业务标签 | `config/sources.yaml` 的 `tags` | 运行时数据源标签 | 描述一个数据源的固定业务覆盖范围，例如财经、科技、文旅；参与文章展示、业务标签筛选与搜索。 |
| 频率词命中业务标签 | `config/frequency_words.txt` 的 `@tags:` | `articles.matched_frequency_tags` | 仅在文章命中对应频率词组后写入，用于表达文章内容的动态业务归属；参与文章展示、业务标签筛选与搜索。 |
| 频率词组 | `config/frequency_words.txt` 的 `[组名]` | `articles.matched_frequency_groups` | 表达具体规则主题，例如 `宠物消费-品牌竞品`；仅参与频率词组展示、筛选与搜索，不可作为业务标签字段替代品。 |

强制规则：

1. 自定义业务标签允许存在；配置中心的频率词标签选项必须由固定标签池与当前频率词文件中的标签动态合并，禁止仅依赖写死清单。
2. `matched_frequency_tags` 与 `matched_frequency_groups` 必须分别存储、分别返回、分别筛选，禁止将词组名写入业务标签或将业务标签当作词组名。
3. 前端的标签展示、业务标签筛选、频率词组筛选和全文搜索必须消费同一套接口字段，不能只显示配置或只依赖 `report_defaults`。
4. 新增、重命名或删除标签时，必须同步检查 `sources.yaml`、`frequency_words.txt`、历史文章重算结果、`/settings/runtime`、`/articles` 和前端筛选选项。
5. 修改标签规则后必须保存频率词配置触发重载与重算；不可假定未重新采集的历史文章会自动获得新标签。

### 6.3 内容详情与关系关键词 / Detail & Relation Keywords

前端文件：`frontend/src/main.tsx`

详情区域规则：

- 阅读、评论、转发、热度显示在发布时间下方，同一行排列。
- “打开原文”按钮显示在指标下方，不放入正文内容框。
- 正文内容框自动换行，按中文标点分段，只有上下滚动。
- 内容关键词区与详情卡片保持一致内边距和排版。

关系抽取规则：

- 地点：从候选地点词和正文中匹配，例如上海、中国、兰州、青海。
- 品牌/关键词：优先保留完整品牌词，例如 `烙色L'ADOR ECOLORS`、巴奴火锅、巴奴毛肚火锅、和府捞面、兰州拉面、青海拉面、兰州牛肉面、硬氪。
- 人物：提取博主、达人等上下文中的引号名称，例如“小黄鸭”“小易”“发梦冲”。
- 排除项：作者名、泛化技术词、无业务含义词不应进入人物或品牌列表。
- 高亮：正文中的地点、品牌/关键词、人物使用对应 `mark-*` 样式标注。

### 6.4 采集、分析与报告 / Collection, Analysis & Report

主要流程：

1. 前端点击“同步并生成”。
2. 调用 `/collect/run-all` 执行所有启用采集器。
3. 调用 `/reports/daily` 生成日报。
4. 调用 `/overview` 与 `/articles` 刷新页面内容。

风险与热度：

- 风险等级来自 `backend/ayx_growth_intel/analysis/scorer.py`。
- 文章热度按 0-100 显示，并在内容关键词区使用渐变条。
- 正负情绪值按 -10 至 +10 显示，并使用渐变条。
- 互动指标只读取由采集器从源响应中结构化写入 `metrics.metric_values` 的字段；前端不得从标题、摘要、URL、排名或热度评分推断、换算或补齐指标。
- 发布时间只使用 RSS 的 `published`/`updated`、授权导入的明确发布时间字段，或上游明确给出的创建时间。`last_seen_at` 仅表示本系统最后一次观察到该记录的时间，不得标为发布时间。

### 6.5 频率词编辑 / Frequency Word Editing

配置文件：`config/frequency_words.txt`

频率词是可执行规则，不是仅用于页面展示的关键词清单。文件由 `backend/ayx_growth_intel/analysis/frequency_rules.py` 解析，采集时通过 `scorer.py` 匹配；命中结果写入文章，并由前端使用。

规则语义：

- `[组名]`: 一个可筛选的频率词组名称。
- `/词1|词2/`: 组内“任一命中”规则；一个组存在此类规则时，至少命中一条才会进入该组。
- `+/词1|词2/`: 必含规则；同一组所有必含规则均需满足。
- `!/词1|词2/`: 排除规则；任一命中即不进入该组。
- `[GLOBAL_FILTER]`: 全局过滤规则；命中后不写入任何频率词组或频率词业务标签。
- `@tags:标签1,标签2`: 命中该组后写入文章 `matched_frequency_tags`，并参与“按业务标签”筛选。

后端配置中心在原始文本编辑器下方提供结构化编辑：

- 全局过滤词 `GLOBAL_FILTER` 增删。
- 关键词组增删。
- 组内关键词添加、删除、整理格式。
- 组标签可配置一个或多个，勾选项基于“固定标签池 + 当前频率词文件已出现的自定义标签”动态生成；例如 `宠物消费` 会正确显示并保持选中状态。
- 支持 `/正则/`、`+必含词`、普通关键词和排除词。

保存与同步规则：

1. 配置中心调用 `/api/save` 保存 `file=frequency`。
2. 后端重新加载频率词规则，并对现有文章执行重算。
3. 匹配结果写入 `articles.matched_frequency_groups` 与 `articles.matched_frequency_tags`。
4. `/settings/runtime` 返回 `frequency_groups[]` 元数据，`/articles` 返回上述文章字段，前端据此展示与筛选。

### 6.6 时间线调度 / Timeline Scheduling

配置文件：`config/timeline.yaml`

后端配置中心提供：

- 当前 preset 显示。
- 预设模板选择。
- 自定义时间段添加，字段包含 key、名称、开始、结束。
- 采集、AI 分析、推送开关。
- 周视图展示深夜静默、工作日、晚间汇总等时间块。

### 6.7 方案、默认配置与锁定 / Profiles, Defaults & Lock

相关目录：

- `config/profiles/`: 用户保存的方案快照。
- `config/defaults/`: 默认配置文件。

规则：

- 页面默认锁定编辑，避免误改生产配置。
- 加载默认只影响当前文件内容，需要保存后才落盘。
- 保存方案用于保留一组配置快照。
- APPLY 用于将当前编辑内容保存到运行配置。
- SAVE & RUN 用于保存并触发刷新/采集/分析。

## 7. 大模型配置与双 AI 运行 / AI Model Configuration & Dual Runtime

### 7.1 Provider 与 Model / Provider & Model

配置文件：

- Provider 与可选模型：`config/ai_models.yaml`
- API Key 与运行密钥：`config/.env`
- 旧兼容字段：`config/sources.yaml` 中的 `ai_report`

内置 Provider：

- Kimi
- 智谱
- DeepSeek
- MiniMax
- OpenAI
- DashScope
- SiliconFlow
- SupXH Gemini
- 自定义 Provider

规则：

- Provider 使用下拉选择。
- Model 使用下拉选择。
- 自定义 Provider 在页面内联表单中新增，字段包括名称、API Base、模型 ID 列表。
- 同一 Provider 下模型 ID 不应重复。
- Provider 名称不应重复。
- API Key 不写入 YAML，只保存到 `config/.env`。

### 7.2 后台 AI 与前端交互 AI / Backend AI & Frontend AI

后端通过 `settings/runtime` 暴露两套 AI 角色：

| 角色 / Role | 环境变量前缀 | 职责 / Responsibility |
| :--- | :--- | :--- |
| 后台采集/分析/报告 AI | `AI_BACKEND_*` | 支撑后台采集、分析、日报生成 |
| 前端交互 AI | `AI_FRONTEND_*` | 支撑未来前端用户交互、问答和情报解释 |

`.env` 字段：

```text
AI_BACKEND_API_KEY=
AI_BACKEND_API_BASE=
AI_BACKEND_MODEL=
AI_BACKEND_TIMEOUT=
AI_BACKEND_SOUL=
AI_FRONTEND_API_KEY=
AI_FRONTEND_API_BASE=
AI_FRONTEND_MODEL=
AI_FRONTEND_TIMEOUT=
AI_FRONTEND_SOUL=
```

配置优先级：

1. `AI_BACKEND_*` 或 `AI_FRONTEND_*`
2. 兼容旧字段 `AI_API_KEY`、`AI_API_BASE`、`AI_MODEL`、`AI_TIMEOUT`
3. YAML 中的 `ai_report`
4. 代码默认值

### 7.3 连接检测、模型读取与延迟显示 / Connection, Model Loading & Latency

接口：

- `/api/check_ai_connection`: 根据 API Base 和 API Key 请求 OpenAI-compatible `/models`，返回成功状态、消息、模型数量和 `latency_ms`。
- `/api/get_ai_models`: 根据 API Base 和 API Key 读取可调用模型列表，失败时回退本地 Provider 模型列表。

交互规则：

- API Base 输入框右侧刷新图标：检测 API Base 与 API Key 是否匹配。
- Model 下拉框右侧刷新图标：读取当前 API Base/API Key 可调用模型并刷新下拉列表。
- 延迟显示在 API Base 下方，单位 ms。
- 颜色规则：
  - `< 100ms`: 深绿。
  - `< 200ms`: 绿色。
  - `200-299ms`: 浅绿。
  - `300-350ms`: 橙色警告。
  - `351-450ms`: 红色。
  - `> 450ms`: 深红。

## 8. Web API / Web APIs

| 路径 / Path | 方法 / Method | 用途 / Purpose | 说明 / Notes |
| :--- | :--- | :--- | :--- |
| `/` | GET | 后端可视化配置中心 | 返回完整 HTML，不再返回 JSON |
| `/api` | GET | 后端服务信息 | 返回 name、developer、health、docs、runtime_settings、frontend |
| `/health` | GET | 健康检查 | Docker 和运维检查使用 |
| `/settings/runtime` | GET | 运行配置 | 返回数据源、默认关键词、行业、频率词组元数据和 AI 角色 |
| `/settings/config` | GET/POST | 兼容配置中心 | 读写 sources 配置 |
| `/config-files` | GET | 配置文件列表 | 返回主要配置文件、是否存在、默认文件状态 |
| `/api/load` | GET | 读取配置文件 | `file=config|sources|frequency|timeline|...` |
| `/api/save` | POST | 保存配置文件 | 写入 `config/` 下对应文件；保存 `file=frequency` 时重载规则并重算现有文章，响应含 `reanalyzed` |
| `/api/profiles/list` | GET | 方案列表 | 读取 `config/profiles/` |
| `/api/profiles/load` | GET | 加载方案 | 按名称读取方案内容 |
| `/api/profiles/save` | POST | 保存方案 | 保存当前配置快照 |
| `/api/refresh` | POST | 刷新触发 | 用于 SAVE & RUN |
| `/api/check_ai_connection` | POST | 检测 AI 连接 | 返回 success、message、latency_ms |
| `/api/get_ai_models` | GET/POST | 获取模型列表 | POST 可传 api_base、api_key、provider |
| `/api/ai-providers` | GET/POST | AI Provider 管理 | 读取/保存 `ai_models.yaml` |
| `/api/ai-settings` | POST | 保存 AI 设置 | 写入 `.env` 并同步必要配置 |
| `/api/report/latest_summary` | GET | 最新内容摘要 | 后端配置中心右侧预览使用 |
| `/api/web/terminal` | GET | Web 终端占位 | 兼容配置中心入口 |
| `/overview` | GET | 首页概览 | 返回 articles、high_risk、platforms 等 |
| `/articles` | GET | 文章列表 | 支持 `limit`、`days`、`q`、风险和情绪参数；返回频率词组与频率词业务标签字段 |
| `/collect/run` | POST | 单任务采集 | 按关键词触发采集 |
| `/collect/run-all` | POST | 全源采集 | 对所有启用源执行采集 |
| `/reports/daily` | POST | 生成日报 | 根据关键词、核心词、行业生成报告 |

## 9. 配置文件范围 / Config File Scope

| 文件 / File | 用途 / Purpose |
| :--- | :--- |
| `config/config.yaml` | AYX 主配置，含基础设置、调度系统、模块化配置 |
| `config/sources.yaml` | AiYX Data Inteli 运行数据源、默认关键词、行业与旧兼容 AI 字段 |
| `config/frequency_words.txt` | 频率词、全局过滤词、关键词组和标签 |
| `config/timeline.yaml` | 推送与采集时间线 |
| `config/ai_analysis_prompt.txt` | 后台分析提示词 |
| `config/ai_translation_prompt.txt` | 翻译提示词 |
| `config/ai_models.yaml` | 大模型 Provider、Base URL 和可选模型 |
| `config/industry_packs.yaml` | 行业词包 |
| `config/skills.yaml` | 技能配置 |
| `config/.env` | API Key、AI 角色运行配置和敏感密钥 |
| `config/defaults/*` | 默认配置文件 |
| `config/profiles/*.yaml` | 方案快照 |

## 10. 数据契约 / Data Contracts

### 10.1 Article

前端 `Article` 主要字段：

- `url`
- `title`
- `platform`
- `source_id`
- `author`
- `summary`
- `published_at`
- `last_seen_at`
- `risk_level`
- `sentiment`
- `score`
- `read_count`
- `like_count`
- `comment_count`
- `share_count`
- `source_metrics`: 源响应中实际存在、由采集器解析并写入的指标键值对；为空时表示源未提供互动数据，不显示合成指标。
- `matched_keywords`
- `matched_core_terms`
- `matched_frequency_groups`: 命中的频率词组名称数组，例如 `宠物消费-品牌竞品`。
- `matched_frequency_tags`: 由命中组 `@tags:` 派生的业务标签数组，例如 `宠物消费`。

### 10.2 RuntimeSettings

前端 `RuntimeSettings` 主要字段：

- `sources[]`: 数据源列表。
- `report_defaults.keywords[]`: 默认关键词。
- `report_defaults.core_terms[]`: 默认核心词。
- `report_defaults.industries[]`: 行业默认配置。
- `frequency_groups[]`: 频率词组元数据，元素包含 `name` 与 `tags[]`；用于前端生成“按频率词组”筛选项。
- `ai_report`: 旧兼容 AI 配置。
- `ai_roles.backend`: 后台 AI。
- `ai_roles.frontend`: 前端交互 AI。

### 10.3 SQLite Schema

`backend/ayx_growth_intel/storage.py` 初始化以下表：

- `sources`
- `articles`
- `comments`
- `metrics`
- `content_chunks`
- `crawl_jobs`
- `report_runs`

`articles` 表额外维护 `matched_frequency_groups`、`matched_frequency_tags` 两个 JSON 文本列。仓储层将其标准化为数组后再由 `/articles` 返回，前端无需自行解析数据库存储格式。

## 11. 部署、路径与运维 / Deployment, Paths & Operations

### 11.1 Docker Compose

文件：`docker-compose.yml`

容器：

- `aiyx-data-inteli-backend`
- `aiyx-data-inteli-frontend`

端口：

- 前端：`15179:80`
- 后端：`18088:8088`

挂载：

- `aiyx_data_inteli_data:/app/data`
- `./config:/app/config`
- `D:/Docker/202606100809-ayx-growth-intel/output/news:/app/legacy/news:ro`

启动命令：

```bash
docker compose up --build -d
```

停止命令：

```bash
docker compose down
```

### 11.2 本地开发命令

后端：

```bash
python -m ayx_growth_intel.api.main --config config/sources.yaml --host 0.0.0.0 --port 8088
```

前端：

```bash
cd frontend
npm install
npm run dev
```

构建验证：

```bash
cd frontend
npm run build
```

Python 编译检查：

```bash
python -m compileall backend/ayx_growth_intel
```

## 12. 项目结构总览 / Project Structure Tree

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
│   └── nginx.conf
├── docs/
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   └── styles/app.css
│   ├── package.json
│   └── vite.config.ts
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## 13. 问题复盘与修复记录 / Issues & Troubleshooting

### 13.1 后端根路径仍显示 JSON

- **表现**: 访问 `http://127.0.0.1:18088/` 只显示后端服务 JSON。
- **原因**: 根路径仍是服务信息接口，配置中心没有融入后端页面。
- **修复**: `/` 改为返回 `render_backend_config_center()`；服务信息移动到 `/api`。
- **验证**: 浏览器访问 `/` 应显示 `AYX GROWTH INTEL · CONFIG CENTER` 可视化配置中心。

### 13.2 前端配置中心仍弹出旧窗口

- **表现**: 点击前端配置中心按钮弹出旧版“数据源与标签”弹窗。
- **原因**: 前端仍保留旧的 `configOverlay` 交互入口。
- **修复**: `openConfigCenter()` 改为跳转后端 `API_BASE + "/"`。
- **验证**: 点击配置中心后进入 `http://127.0.0.1:18088/`。

### 13.3 平台筛选缺少部分数据源

- **表现**: 已配置 11 个热榜、17 个 RSS，但平台筛选只显示少数平台。
- **原因**: 选项来源依赖已入库文章或部分运行数据。
- **修复**: 平台选项来自所有启用数据源；标签来自数据源配置。
- **验证**: 平台下拉应包含所有启用源名称。

### 13.4 标签没有显示固定属性

- **表现**: RSS、热榜没有作为标签显示。
- **原因**: 固定数据源属性被当成人工标签处理。
- **修复**: `type=rss` 自动补 `RSS源`，`type=hotlist` 自动补 `热榜`。
- **验证**: 文章卡片、详情卡片和数据源列表均显示固定标签。

### 13.5 内容详情横向滚动

- **表现**: 正文内容出现横向滚动条。
- **原因**: 长 URL 或长文本未强制换行。
- **修复**: 详情正文使用自动换行、段落分割和纵向滚动。
- **验证**: 正文只上下滚动，长 URL 不撑宽详情卡片。

### 13.6 阅读数显示为 0

- **表现**: 正文摘要中有阅读数，但指标卡片显示 0。
- **原因**: metrics 表字段为空时未从摘要文本兜底解析。
- **修复**: 前端增加 `displayReadCount`、`displayCommentCount`、`displayShareCount` 文本解析。
- **验证**: 摘要中 `阅读数: 23` 时卡片显示阅读 23。

### 13.7 品牌与人物抽取不完整

- **表现**: 烙色、巴奴火锅、和府捞面、兰州拉面等品牌未显示；博主“小黄鸭”“小易”等人物未提取。
- **原因**: 关系关键词候选词和上下文规则不足，且误把作者名当人物。
- **修复**: 增加品牌候选词、完整英文品牌保留、博主/达人引号名称抽取、作者名排除。
- **验证**: 内容关键词区显示完整品牌词，正文对应词高亮。

### 13.8 大模型配置缺少 KEY 与模型读取

- **表现**: 配置中心只显示简单模型字段，缺少 API Key、Provider、模型列表读取和自定义能力。
- **原因**: 后端页面尚未迁移旧版可视化配置中心的大模型模块。
- **修复**: 增加 Provider 下拉、Model 下拉、API Base、API Key、Timeout、SOUL、双 AI 角色、连接检测、模型读取和自定义 Provider。
- **验证**: API Key 保存到 `.env`；模型列表可通过刷新图标读取。

### 13.9 自定义模型使用浏览器弹窗

- **表现**: 点击自定义后出现浏览器原生 prompt。
- **原因**: 早期实现为了快速输入名称使用 `prompt()`。
- **修复**: 改为配置框架内联表单。
- **验证**: 自定义 Provider 不离开右侧配置面板，不出现浏览器弹窗。

### 13.10 检测连接按钮位置不符合要求

- **表现**: 检测连接是底部普通按钮。
- **原因**: 控件布局未按 API Base/Model 字段归位。
- **修复**: API Base 和 Model 右侧各放一个刷新图标按钮；底部重复按钮移除。
- **验证**: API Base 右侧检测连接，Model 右侧读取模型列表。

## 14. 维护规则与后续建议 / Maintenance Rules

- 新增数据源必须写入 `config/sources.yaml`，并明确 `type`、`platform`、`tags` 和 `enabled`。
- 固定标签由数据源 `type` 决定，不要求用户重复输入。
- 新增、重命名或删除标签必须遵守“6.2 标签规范与约束”：核对标签来源、频率词重算、运行时接口字段和前端筛选结果，避免配置、存储与展示断链。
- 新增模型 Provider 必须写入 `config/ai_models.yaml`，API Key 只写入 `config/.env`。
- 修改配置中心功能时优先更新 `backend/ayx_growth_intel/api/config_center_view.py`，不要恢复前端弹窗配置中心。
- 修改前端详情布局时必须检查：指标同行、打开原文位置、正文自动换行、关系关键词内边距和高亮。
- 修改采集或数据库字段时必须同步 `/overview`、`/articles` 和前端 `Article` 类型。
- Docker 变更后使用 `docker compose up --build -d` 重建，并验证 `15179` 与 `18088` 两个入口。

## 15. 2026-07-16 更新记录 / Daily Update Log

### 15.1 AI 增长情报报告生成链路调整

- **背景**: 生成报告一度表现为围绕单一品牌或少数事件展开，缺少对全部采集数据源的总结归纳。
- **调整范围**:
  - `backend/ayx_growth_intel/analysis/report_generator.py`: 压缩给模型的上下文时增加去重后的 `event_catalog`、`source_wide_overview` 和 `analysis_requirements`。
  - `frontend/src/main.tsx`: 前端报告渲染适配新的 `GrowthIntelReport` 字段，优先展示“竞品战情与增长机会、消费者态度与购买阻力、舆情发展与风险信号、专业来源与产业增量、利弊分析、增长建议、决策摘要”等结构化内容。
  - `backend/tests/test_daily_report_api.py`: 补充模型上下文去重、schema 契约和报告字段测试。
- **结果**: 报告从“单点品牌解读”改为“全量数据源信号归纳 + 增长机会 + 风险提示”的分析框架。
- **验证**: `pytest -q backend/tests/test_daily_report_api.py`、`npm run build`、`docker compose up -d --build backend frontend`。

### 15.2 热点词云模块新增

- **背景**: 前端需要在每次同步数据源后，根据全量来源热度展示动态交互式热点词云，而不是静态图片。
- **新增能力**:
  - `GET /api/hot-words`: 后端输出热词、热度、出现次数、来源、行业和样例标题。
  - 前端新增 `HotWordCloud` 组件，使用 SVG 原生文本渲染，不新增第三方词云依赖。
  - 词大小与热度相关；颜色与行业相关；鼠标 hover 显示热度、条数、行业和来源；点击热词会写入搜索词并跳转到证据流。
  - 样式增加入场动画、hover 缩放、描边和浮层 tooltip。
- **涉及文件**:
  - `backend/ayx_growth_intel/api/main.py`
  - `backend/ayx_growth_intel/storage.py`
  - `frontend/src/main.tsx`
  - `frontend/src/styles/app.css`
  - `backend/tests/test_daily_report_api.py`
- **验证**: `pytest` 7 passed、`npm run build` 通过，前后端容器已重建。

### 15.3 热点词云性能与容错修复

- **问题**: 初版 `/api/hot-words` 复用 `latest_articles`，会带出正文聚合和 content chunk 查询；在较大数据量下触发 SQLite 查询异常或超时，前端又将词云请求与核心概览请求放在同一个 `Promise.all` 中，导致附加模块失败被误报成“无法连接后端”。
- **修复**:
  - `backend/ayx_growth_intel/storage.py`: 新增 `latest_article_signals()` 轻量查询，只读取词云需要的字段，不聚合正文。
  - `backend/ayx_growth_intel/api/main.py`: `/api/hot-words` 改用轻量查询，并对 `limit`、`days` 做上限保护。
  - `frontend/src/main.tsx`: `refreshOverview()` 拆分核心请求和词云请求；词云失败只清空词云，不再影响概览、文章和报告区域。
  - `backend/tests/test_daily_report_api.py`: 增加接口回归测试，确保词云接口走轻量 signals 查询。
- **结果**: 后端服务未启动与附加模块失败不再混淆；首页核心数据不会因词云接口异常整体失败。

### 15.4 热度解析修正

- **问题**: 部分热榜数据的 `heat_score` 和 metrics 为 0，但原始 `raw_json.summary` 中有 `10.0万` 等热度文本；同时初版解析会误吃 URL 中的长数字，导致异常巨大的热度值。
- **修复**:
  - `article_hot_word_heat()` 增加从 `summary` 和 `raw_json.summary/hot/value` 兜底解析热度。
  - `parse_heat_text()` 只接受带 `万/亿` 的热度文本或纯数字指标，避免把 URL、文章 ID、路径数字当热度。
  - 增加 `test_hot_word_heat_uses_raw_summary_fallback()` 覆盖 `10.0万` 和 URL 长数字场景。

### 15.5 今日错误复盘索引

本日错误复盘已单独沉淀为：

- `docs/202607161650_aiyx-data-inteli_错误复盘_热点词云与报告链路_V1.0.md`

后续涉及新增前端附加模块、AI 报告上下文、SQLite 查询或首页刷新链路时，应优先参考该错误复盘中的“防复发规则”。

## 16. 2026-08-12 数据源质量与元数据复盘 / Source Quality & Metadata Retrospective

### 16.1 数据真实性约束

互动数、发布时间和摘要必须来自数据源响应，或通过技术手段直接取得的原文元数据。系统禁止虚拟数据、推算数据、统一模板指标，以及由标题、URL、排名反推的字段。源未提供的字段保持为空，并在页面明确标注为“源未提供”。

### 16.2 已移除的无效数据源

以下 6 个源在实时检查中不可作为稳定 RSS 内容源，已从 `config/sources.yaml` 移除，并清除历史文章：

| 数据源 | 实测结果 | 处理 |
| :--- | :--- | :--- |
| `36kr` | 返回 HTML 页面，不是 RSS XML | 移除 |
| `chinaventurenews116`（投中网） | Cloudflare `403` | 移除 |
| `36krlife` | `503` | 移除 |
| `36krcontact` | `503` | 移除 |
| `36krccs` | `503` | 移除 |
| `baiduhot`（百度实时热点 RSS） | 请求超时 | 移除 |

清理结果：共清除上述源的 970 条历史文章；数据库复核确认已移除源残留文章为 0。

### 16.3 本轮已完成修复

#### 16.3.1 验证码页面误作正文或摘要

- **表现**: 上海本地宝等 RSS 条目或原文请求返回“拼图块、拖动蓝色、验证超时”等验证页文本，被展示为摘要或正文。
- **根因**: RSS 摘要和原文请求的内容质量校验不一致，原文抓取结果没有经过验证码特征过滤。
- **修复**: 在 `content_quality.py` 定义验证码特征；`rss_collector.py` 对 RSS 摘要和原文抓取结果执行同一校验。验证页不生成文章记录；能够直连获取真实正文的条目仍保留。
- **验证**: 上海本地宝复采由 10 条降为 6 条有效正文，验证码文本和乱码计数均为 0。

#### 16.3.2 Hacker News 元数据误作摘要

- **表现**: Hacker News RSS 的 `Article URL`、`Comments URL`、`Points`、`# Comments` 被展示为摘要。
- **根因**: 该 RSS 的摘要实际是元数据块，不是文章摘要。
- **修复**: `rss_collector.py` 仅对 `hacker-news` 解析源内明确存在的 `Points` 和 `# Comments`，分别写为“积分”“评论”；URL 元数据不再进入摘要。
- **验证**: Hacker News 伪摘要残留为 0，已存在真实源指标记录。

#### 16.3.3 未声明编码导致正文乱码

- **表现**: 个别网页正文出现 `å¯¼è¯­` 形式的 UTF-8 乱码。
- **根因**: 上游未声明 charset 时，HTTP 客户端退回 ISO-8859-1 解码。
- **修复**: `content_extractor.py` 在响应未声明有效编码时使用探测到的响应编码解码原始字节；无法判定时保持原响应文本，不做猜测性替换。
- **验证**: 上海本地宝复采样本乱码计数为 0。

### 16.4 已确认的程序缺陷与本轮修复

#### 16.4.1 RSS 内嵌互动字段未写入指标表（已修复）

- **表现**: 红餐网卡片显示“未采集互动数据”，但原始 RSS 明确包含 `阅读数`、`点赞数`、`收藏数`、`转发数`、`评论数`、`热度`；CBNData、钛媒体和新浪旅游 RSS 也包含阅读数或热度。
- **根因**: `RssCollector` 会保存摘要和正文，但当前除 Hacker News 外未解析 RSS HTML 内的互动字段，所以 `metrics` 表没有对应记录，前端按数据契约显示为空。
- **修复**: 在 RSS 采集器增加严格字段解析器，只匹配源响应中明确存在的 `阅读数`、`点赞数`、`收藏数`、`转发数`、`评论数`、`热度`及其数值，写入 `metrics.metric_values`。当标准 RSS 日期缺失时，只接受源内明确标注的 `创建时间`，不做时区推算。未出现的字段不写入，不用 `0` 补齐；自然语言中的“热度高”等不得被识别为指标。
- **回填验证**: 新浪旅游 RSS 成功写入 23 条真实热度；钛媒体成功写入 8 条真实指标，例如“阅读 1822”“阅读 11813、点赞 1、收藏 2”。红餐网源在本轮回填时 HTTP 超时，未用历史值或默认值填充，待源恢复后按同一规则重新采集。
- **验收结果**: 数据库中有真实指标的来源仅为新浪旅游、钛媒体、Hacker News；空指标记录为 0。其他源页面显示“源未提供互动数据”。

#### 16.4.2 热榜 API 不可用时错误呈现历史回退数据（已修复）

- **表现**: 抖音、知乎、微博、今日头条等热榜条目显示“采集 2026-08-12 12:12”，但没有发布时间、摘要和互动数据。
- **根因**: 实时热榜 API `https://newsnow.busiyi.world/api/s` 返回 Cloudflare `403` 后，系统回退到 `/app/legacy/news` 的历史库。历史记录仅含标题、URL、排名、`first_crawl_time`、`last_crawl_time` 和 `crawl_count`，没有文章发布时间、摘要或互动元数据；保存流程又将本次同步时间写入 `last_seen_at`，造成“刚采集”的误解。
- **已核验证据**: 抖音、知乎等历史记录的源 `last_crawl_time` 均为 `08-01`；直连知乎文章为 `403`，抖音初始 HTML 是动态空壳，常规 HTTP 抓取不能合法补全正文或指标。
- **修复**: 移除 `HotlistCollector` 的历史库回退路径；实时 API 请求失败或返回空结果时，该源采集任务明确失败，不返回旧文章。仓储启动迁移会清除带 `crawl_count` 的历史回退记录及其关联正文、评论、指标和事件关系。
- **界面修复**: 缺失字段改为“源未提供发布时间”“源未提供互动数据”；`last_seen_at` 改标为“记录入库”，不再写成采集时间或发布时间。
- **验收结果**: 历史热榜回退记录为 0；实时 API `403` 时不会再生成伪新鲜热榜内容。只有恢复可验证的实时源或接入授权接口后才会重新出现相应热榜数据。

### 16.5 数据源能力边界，不属于程序缺陷

| 情况 | 示例 | 说明 |
| :--- | :--- | :--- |
| 源不提供发布时间 | 上海本地宝、小绿文部分条目 | RSS 原始 entry 没有 `published`/`updated`，不能补发布时间。 |
| 源不提供摘要 | 部分抖音、知乎历史热榜条目 | 原始记录只有标题与 URL，不得自动生成摘要。 |
| 源不提供互动数据 | 多数普通 RSS 文章 | RSS 协议不保证阅读、点赞、评论或转发字段；缺失时保持为空。 |
| 反爬或动态页面 | 知乎、抖音 | 知乎直连 `403`，抖音初始 HTML 无正文；没有授权 API 或合规浏览器采集方案前不可补全。 |

### 16.6 验证结果与防复发规则

验证命令：

```powershell
$env:PYTHONPATH = (Resolve-Path 'backend').Path
python -m pytest backend/tests
```

结果：24 项测试全部通过；`GET http://127.0.0.1:18088/health` 返回 `{"status":"ok"}`。数据库复核确认：已移除源文章 0、验证码摘要/正文 0、Hacker News 伪摘要 0。

防复发规则：

1. 新增源必须先验证 HTTP 状态、Content-Type、RSS/XML 解析结果、条目数量、发布时间字段和可用元数据字段。
2. 采集器负责结构化提取源字段；前端只展示 `source_metrics`，不得解析文本兜底或计算指标。
3. 历史快照与实时采集必须使用不同状态和时间字段，禁止用本次同步时间伪装源发布时间或源抓取时间。
4. 验证码页、反爬页、错误页和纯元数据页不得作为正文或摘要入库。
5. 每次调整采集器后，至少执行目标源复采、数据库残留审计和 `backend/tests`。

### 16.7 频率词配置未进入运行链路（已修复）

- **表现**: 后端配置中心能编辑 `frequency_words.txt`，但自定义频率词组不产生文章匹配结果；前端“按关键词”只使用报告默认关键词与核心词，无法按频率词组查看内容。截图中的自定义标签（如 `宠物消费`）仅在上方文本标签显示，未在固定勾选项中保持选中状态。
- **根因**: 频率词文件此前仅被配置中心读取、编辑和保存，`CollectionPipeline` 与 `score_article()` 未加载规则；保存 `file=frequency` 也未触发运行时规则重载。前端行业筛选只读取数据源标签，关键词筛选只读取 `report_defaults`，未消费频率词组元数据或文章命中结果。
- **修复**:
  - 新增 `backend/ayx_growth_intel/analysis/frequency_rules.py`，解析 `[GLOBAL_FILTER]`、词组、`/正则/`、`+必含`、`!排除` 和 `@tags:`。
  - `CollectionPipeline` 将规则传入评分器；命中结果写入 `matched_frequency_groups`、`matched_frequency_tags`。
  - SQLite schema 与迁移补充两个频率词命中字段；旧库自动加列。
  - 保存频率词后重新加载规则，并重算现有文章；接口响应的 `reanalyzed` 返回重算数量。
  - `/settings/runtime` 返回 `frequency_groups[]`，`/articles` 将频率词命中字段标准化为数组。
  - 配置中心标签池合并当前频率词中的自定义标签；前端新增“按频率词组”，业务标签筛选合并数据源标签和频率词 `@tags:`，文章卡片与详情显示命中词组。
- **验证**:
  - 新增 `backend/tests/test_frequency_rules.py`，覆盖必含、命中、排除、全局过滤和多标签写入。
  - 新增 API 回归：保存频率词后，已入库的“麦富迪猫粮推出宠物营养新品”被重算为 `宠物消费-品牌竞品` 和 `宠物消费`。
  - 执行 `pytest backend/tests -q`，34 项通过；执行 `npm run build`，TypeScript 检查与 Vite 生产构建通过。

防复发规则：

1. 任何新增的可编辑配置都必须明确其运行时加载点、影响的数据字段、消费接口和前端展示位置；不得只完成编辑器而不接入业务链路。
2. 标签的来源必须区分数据源固定属性、数据源业务标签和频率词命中业务标签；前端筛选应使用与显示相同的数据契约。
3. 修改频率词规则格式、评分器或文章 schema 时，必须覆盖保存重载、历史重算、`/settings/runtime`、`/articles` 和前端构建验证。

## 17. 整合结论 / Consolidated Conclusion

AiYX Data Inteli 当前已经从单纯的数据源配置与文章展示，升级为前端情报舱加后端可视化配置中心的双页面系统。前端负责高密度情报浏览、筛选、关系关键词和报告触发；后端负责配置文件、数据源、标签、关键词、时间线、方案、默认配置和大模型运行环境。

本版文档覆盖当前项目的页面排版、风格、元素、功能、内容、路径、接口、配置文件、部署方式和近期修复记录。后续维护应优先更新本文档，而不是继续把 `AYX Growth Intel` 旧版文档当作当前项目的唯一技术说明。
