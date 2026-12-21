# 运行日志系统修复总结 / Log System Fix Summary

**修复日期 / Fix Date**: 2026-10-23 13:20
**修复人 / Fixed By**: DEVD + Claude Code

---

## 问题描述 / Problem Description

### 问题1：按钮位置错误
- **现象**：「查看完整日志」按钮出现在配置中心页面底部
- **预期**：按钮应该出现在页面顶部，方便快速访问

### 问题2：日志文件不存在错误
- **现象**：点击「查看完整日志」后显示错误：`{"detail":"此日志文件不存在"}`
- **原因**：系统启动时未自动创建日志目录和日志文件
- **预期**：程序运行时应自动创建日志文件，文件名格式为 `YYYYMMDDHHmm aiyx intel runtime log.log`

---

## 修复方案 / Solution

### 1. 按钮位置调整

**文件**: `backend/ayx_growth_intel/api/config_center_view.py`

#### 修改1：顶部添加按钮（第41-51行）
```html
<div class="actions">
  <button class="ghost" onclick="loadAll()">读取配置</button>
  <button id="lockBtn" class="locked" onclick="toggleLock()">锁定编辑</button>
  <button class="ghost" onclick="loadDefaultFile()">加载默认</button>
  <button class="ghost" onclick="openLoadProfileDialog()">读取方案</button>
  <button class="ghost" onclick="openSaveProfileDialog()">保存方案</button>
  <button class="ghost" onclick="copyActive()">复制</button>
  <button class="green" onclick="saveActive()">保存配置</button>
  <button class="orange" onclick="saveAndRun()">SAVE & RUN</button>
  <button class="green" onclick="openFullLogViewer()">运行日志</button>  <!-- 新增 -->
  <button class="ghost" onclick="location.href='http://127.0.0.1:15179/'">返回前端</button>
</div>
```

#### 修改2：底部移除重复按钮（第131行）
```html
<!-- 修改前 -->
<div class="row">
  <h2>运行日志</h2>
  <button onclick="loadRuntimeLogs()">刷新</button>
  <button onclick="openFullLogViewer()">查看完整日志</button>  <!-- 删除此按钮 -->
</div>

<!-- 修改后 -->
<div class="row">
  <h2>最新运行日志</h2>
  <button onclick="loadRuntimeLogs()">刷新</button>
</div>
```

---

### 2. 日志系统自动创建功能

**文件**: `backend/ayx_growth_intel/runtime_logging.py`

#### 核心改进
1. **自动创建logs目录**
2. **生成规范的日志文件名**：`YYYYMMDDHHmm aiyx intel runtime log.log`
3. **同时输出到文件和控制台**
4. **创建当前日志链接文件**：`runtime_current.log`（存储实际日志路径）
5. **UTF-8编码保证中文正常显示**

```python
def configure_runtime_logging() -> logging.Logger:
    """配置运行时日志系统，自动创建日志目录和文件"""
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger

    # 创建日志目录
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # 生成日志文件名：时间戳 + aiyx intel + runtime log
    current_time = datetime.now().strftime("%Y%m%d%H%M")
    log_filename = f"{current_time} aiyx intel runtime log.log"
    log_file = logs_dir / log_filename

    # 配置文件处理器（UTF-8编码）
    file_handler = logging.FileHandler(log_file, encoding="utf-8", mode="a")
    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    )
    logger.addHandler(file_handler)

    # 配置控制台处理器（UTF-8编码）
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    )
    logger.addHandler(console_handler)

    logger.setLevel(logging.INFO)
    logger.propagate = False

    # 创建当前日志链接文件
    current_log_link = logs_dir / "runtime_current.log"
    try:
        if current_log_link.exists():
            current_log_link.unlink()
        current_log_link.write_text(str(log_file.absolute()), encoding="utf-8")
    except Exception:
        pass

    logger.info(f"运行日志系统已启动，日志文件：{log_file}")
    return logger
```

---

### 3. 后端API适配新日志格式

**文件**: `backend/ayx_growth_intel/api/main.py`

#### `/api/logs/list` 端点改进（第511行）
- 匹配新的日志文件命名格式：`*aiyx intel runtime log.log`
- 提取日期时间部分用于选择器显示
- 返回文件名、大小、时间戳

```python
@app.get("/api/logs/list")
def api_logs_list() -> dict[str, Any]:
    """列出可用的历史日志文件"""
    logs_dir = Path("logs")
    logs = []
    if logs_dir.exists():
        # 匹配新的命名格式：YYYYMMDDHHmm aiyx intel runtime log.log
        for log_file in sorted(logs_dir.glob("*aiyx intel runtime log.log"), reverse=True):
            try:
                stat = log_file.stat()
                size_kb = stat.st_size / 1024
                # 提取日期时间部分
                date_str = log_file.stem.split()[0] if log_file.stem else log_file.name
                logs.append({
                    "date": date_str,
                    "filename": log_file.name,
                    "size": f"{size_kb:.2f} KB",
                    "timestamp": int(stat.st_mtime)
                })
            except Exception:
                pass
    return {"success": True, "logs": logs}
```

#### `/api/logs/read` 端点改进（第533行）
- 支持读取 `runtime_current.log` 链接指向的实际文件
- 回退机制：如果链接失败，查找最新的日志文件
- 根据日期参数读取历史日志

```python
@app.get("/api/logs/read")
def api_logs_read(date: str = "current") -> dict[str, Any]:
    """读取指定日期的日志内容"""
    logs_dir = Path("logs")

    if date == "current":
        # 读取当前日志链接指向的文件
        current_log_link = logs_dir / "runtime_current.log"
        if current_log_link.exists():
            try:
                actual_log_path = current_log_link.read_text(encoding="utf-8").strip()
                log_file = Path(actual_log_path)
            except Exception:
                # 回退：查找最新的日志文件
                log_files = sorted(logs_dir.glob("*aiyx intel runtime log.log"), reverse=True)
                log_file = log_files[0] if log_files else None
        else:
            log_files = sorted(logs_dir.glob("*aiyx intel runtime log.log"), reverse=True)
            log_file = log_files[0] if log_files else None
    else:
        # 根据日期查找对应的日志文件
        log_file = logs_dir / f"{date} aiyx intel runtime log.log"

    if not log_file or not log_file.exists():
        raise HTTPException(status_code=404, detail="日志文件不存在")

    try:
        content = log_file.read_text(encoding="utf-8")
        return {
            "success": True,
            "content": content,
            "timestamp": time.time(),
            "date": date,
            "filename": log_file.name
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取日志失败: {str(e)}")
```

---

### 4. 前端日期格式化优化

**文件**: `backend/ayx_growth_intel/api/config_center_view.py`

#### 日志日期选择器改进（第1663行）
- 格式化显示：`YYYYMMDDHHmm` → `YYYY-MM-DD HH:mm`
- 提升用户体验，日期时间一目了然

```javascript
async function loadAvailableLogDates() {
  try {
    const result = await requestJson('/api/logs/list');
    const selector = $('logDateSelector');
    selector.innerHTML = '<option value="current">当前运行日志</option>';
    if (result.logs && result.logs.length > 0) {
      result.logs.forEach(log => {
        const option = document.createElement('option');
        option.value = log.date;
        // 格式化日期时间显示：YYYYMMDDHHmm -> YYYY-MM-DD HH:mm
        const dateStr = log.date.length === 12
          ? `${log.date.substring(0,4)}-${log.date.substring(4,6)}-${log.date.substring(6,8)} ${log.date.substring(8,10)}:${log.date.substring(10,12)}`
          : log.date;
        option.textContent = `${dateStr} (${log.size})`;
        selector.appendChild(option);
      });
    }
  } catch (error) {
    console.error('加载日志列表失败:', error);
  }
}
```

---

## 验证结果 / Verification Results

### ✅ 日志文件自动创建
```bash
$ ls logs/*.log
logs/202610231317 aiyx intel runtime log.log
logs/202610231318 aiyx intel runtime log.log
logs/202610231319 aiyx intel runtime log.log
logs/runtime_current.log
```

### ✅ 日志内容正常记录
```
2026-10-23 13:19:16 [INFO] aiyx.runtime - 运行日志系统已启动，日志文件：logs\202610231319 aiyx intel runtime log.log
2026-10-23 13:19:16 [INFO] aiyx.runtime - 测试信息日志
2026-10-23 13:19:16 [WARNING] aiyx.runtime - 测试警告日志
2026-10-23 13:19:16 [ERROR] aiyx.runtime - 测试错误日志
```

### ✅ 按钮位置正确
- 「运行日志」按钮已移至配置中心页面顶部
- 底部仅保留「最新运行日志」标题和「刷新」按钮

---

## 特性总结 / Features Summary

### 日志文件命名规范
- **格式**: `YYYYMMDDHHmm aiyx intel runtime log.log`
- **示例**: `202610231319 aiyx intel runtime log.log`
- **优势**: 
  - 文件名包含完整时间信息
  - 易于识别和排序
  - 符合用户需求规范

### 日志系统特性
1. ✅ **自动创建**：程序启动时自动创建 `logs/` 目录和日志文件
2. ✅ **双输出**：同时输出到文件和控制台
3. ✅ **UTF-8编码**：保证中文内容正常显示
4. ✅ **格式化时间**：统一的时间格式 `YYYY-MM-DD HH:MM:SS`
5. ✅ **日志级别**：INFO、WARNING、ERROR 等标准级别
6. ✅ **当前日志链接**：通过 `runtime_current.log` 快速定位最新日志
7. ✅ **历史日志管理**：自动列出所有历史日志，支持按日期查看
8. ✅ **自动刷新**：前端支持自动刷新当前日志
9. ✅ **下载功能**：支持下载日志文件

---

## 文件修改清单 / Modified Files

1. `backend/ayx_growth_intel/runtime_logging.py` - 日志系统核心改进
2. `backend/ayx_growth_intel/api/main.py` - 日志API端点适配
3. `backend/ayx_growth_intel/api/config_center_view.py` - UI布局和前端逻辑优化

---

## 使用说明 / Usage

### 启动后端服务
```bash
cd backend
python -m ayx_growth_intel.api.main
```

### 访问配置中心
1. 打开浏览器访问：`http://127.0.0.1:18088`
2. 点击顶部「运行日志」按钮
3. 在弹出的日志查看器中：
   - 查看实时日志
   - 选择历史日志
   - 下载日志文件
   - 自动刷新（默认开启）

---

## 后续建议 / Future Improvements

1. **日志轮转**：添加日志文件大小限制和自动归档机制
2. **日志过滤**：前端支持按日志级别、关键词过滤
3. **日志搜索**：支持全文搜索历史日志
4. **日志告警**：ERROR级别日志自动通知
5. **日志统计**：显示日志级别分布图表

---

**修复完成 / Fix Completed** ✅
