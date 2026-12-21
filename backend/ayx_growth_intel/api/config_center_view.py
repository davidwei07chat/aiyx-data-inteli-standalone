from __future__ import annotations


def render_backend_config_center() -> str:
    return r"""
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="icon" href="data:," />
  <title>AiYX DATA INTELI 配置中心</title>
  <style>
    :root{--ink:#172033;--muted:#68707d;--line:#e3e7ee;--paper:#fff;--canvas:#f5f3f2;--brand:#1f6bff;--brandSoft:#eef5ff;--dark:#0d1c32;--action:#ff5722;--green:#16825d;--risk:#b42318;--warn:#a15c07}
    *{box-sizing:border-box} body{margin:0;background:var(--canvas);color:var(--ink);font-family:Manrope,"Microsoft YaHei",Arial,sans-serif} button,input,select,textarea{font:inherit} button{border:0;border-radius:8px;min-height:38px;padding:0 13px;font-weight:850;cursor:pointer}
    .shell{max-width:1500px;margin:0 auto;padding:18px 24px 28px;display:grid;gap:14px}
    .top{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.96);border:1px solid var(--line);border-radius:8px;box-shadow:0 18px 55px rgba(13,28,50,.06);padding:13px 16px;display:flex;justify-content:space-between;gap:16px;align-items:center}
    .brand small{color:var(--brand);font-weight:950;letter-spacing:.06em}.brand h1{margin:2px 0 0;font-size:23px;line-height:1.1}.brand p{margin:4px 0 0;color:var(--muted);font-size:13px}.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.ghost{background:#fff;border:1px solid #d0d5dd;color:var(--dark)}.primary{background:var(--dark);color:#fff}.orange{background:var(--action);color:#fff}.green{background:var(--green);color:#fff}.danger{background:#fff1f1;color:var(--risk);border:1px solid #ffd0d0}.locked{background:#fff7ed;color:#9a3412;border:1px solid #fed7aa}
    .metrics{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}.metric{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px}.metric span{display:block;color:var(--muted);font-size:12px;font-weight:850}.metric strong{font-size:25px;line-height:1.2}
    .layout{display:grid;grid-template-columns:270px minmax(0,1fr) 360px;gap:14px;align-items:start}.panel{background:#fff;border:1px solid var(--line);border-radius:8px;box-shadow:0 18px 50px rgba(13,28,50,.04);overflow:hidden}.head{padding:13px 14px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:10px;align-items:center}.head h2{margin:0;font-size:16px}.body{padding:14px;display:grid;gap:12px}
    .tabs{display:grid;gap:8px}.tab{width:100%;text-align:left;background:#fff;border:1px solid var(--line);display:grid;gap:3px;height:auto;padding:10px}.tab.active{border-color:var(--brand);background:var(--brandSoft);box-shadow:inset 3px 0 0 var(--brand)}.tab b{font-size:13px}.tab small{color:var(--muted);font-weight:700}.pill{display:inline-flex;align-items:center;border-radius:5px;padding:3px 7px;background:#eef4ff;color:#175cd3;font-size:12px;font-weight:850}.pill.hot{background:#fff2dc;color:#9a5b00}.pill.off{background:#f2f4f7;color:#667085}.pill.ok{background:#e9f8f1;color:#047857}.pill.warn{background:#fff7ed;color:#b45309}.tag-hot{background:rgba(255,153,0,.14);color:#9a5b00;border-color:rgba(255,153,0,.25)}.tag-region{background:rgba(14,165,233,.12);color:#0369a1;border-color:rgba(14,165,233,.24)}.tag-finance{background:rgba(22,163,74,.12);color:#047857;border-color:rgba(22,163,74,.24)}.tag-tech{background:rgba(79,70,229,.12);color:#4338ca;border-color:rgba(79,70,229,.24)}.tag-culture{background:rgba(219,39,119,.10);color:#be185d;border-color:rgba(219,39,119,.22)}.tag-education{background:rgba(124,58,237,.10);color:#6d28d9;border-color:rgba(124,58,237,.22)}.tag-military{background:rgba(71,85,105,.12);color:#475569;border-color:rgba(71,85,105,.24)}.tag-international{background:rgba(8,145,178,.12);color:#0e7490;border-color:rgba(8,145,178,.24)}.tag-consumer{background:rgba(234,88,12,.11);color:#c2410c;border-color:rgba(234,88,12,.23)}.tag-food{background:rgba(217,45,32,.10);color:#b42318;border-color:rgba(217,45,32,.22)}.tag-life{background:rgba(13,148,136,.11);color:#0f766e;border-color:rgba(13,148,136,.23)}.tag-other{background:rgba(100,116,139,.10);color:#64748b;border-color:rgba(100,116,139,.22)}
    .editorTools{display:flex;gap:8px;flex-wrap:wrap}.editor{width:100%;min-height:560px;border:1px solid #d0d5dd;border-radius:8px;padding:12px;font-family:Consolas,"Microsoft YaHei",monospace;font-size:13px;line-height:1.55;resize:vertical;background:#fff;white-space:pre;overflow:auto}.editor:disabled,.field:disabled{background:#f6f7f9;color:#7a8290}.field{width:100%;border:1px solid #d0d5dd;border-radius:8px;padding:9px 10px;background:#fff;min-width:0}
    .split{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.form{display:grid;gap:10px}.form label{display:grid;gap:5px;color:var(--muted);font-size:12px;font-weight:850}.fieldLabel{display:flex;align-items:center;gap:5px;color:var(--muted);font-size:12px;font-weight:850}.help{position:relative;display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border:1px solid #cbd5e1;border-radius:999px;background:#fff;color:#667085;font-size:11px;font-weight:950;line-height:1}.help::after{content:attr(data-tip);position:absolute;right:0;bottom:calc(100% + 7px);z-index:30;width:230px;padding:8px 10px;border:1px solid #d0d5dd;border-radius:8px;background:#172033;color:#fff;font-size:12px;font-weight:700;line-height:1.45;box-shadow:0 10px 30px rgba(13,28,50,.18);opacity:0;pointer-events:none;transform:translateY(4px);transition:.12s}.help:hover::after{opacity:1;transform:translateY(0)}.kv{display:grid;gap:8px}.kvRow{display:flex;justify-content:space-between;gap:12px;border-bottom:1px solid #edf0f4;padding-bottom:8px;font-size:13px}.kvRow span:last-child{text-align:right;color:var(--muted)}.timelineSummary{display:grid;gap:9px}.timelineSummary .summaryTop{border:1px solid var(--line);border-radius:8px;background:#fbfcff;padding:9px;display:grid;gap:5px}.timelineDay{border:1px solid var(--line);border-radius:8px;padding:9px;background:#fff;display:grid;gap:6px}.timelineDay b{font-size:13px}.timelineSlot{display:grid;gap:3px;border-top:1px solid #edf0f4;padding-top:6px;color:#475467;font-size:12px;line-height:1.4}.sourceList,.previewList,.profileList{display:grid;gap:7px;max-height:350px;overflow:auto}.sourceItem{border:1px solid var(--line);border-radius:8px;padding:9px;background:#fff;display:grid;gap:5px}.sourceItem b{font-size:13px}.sourceItem small{color:var(--muted)}.chips{display:flex;gap:5px;flex-wrap:wrap}
    .keywordCloud{display:flex;gap:7px;flex-wrap:wrap;max-height:170px;overflow:auto}.keywordCloud .pill{background:#f5f8ff}.preview{border-top:1px solid #edf0f4;padding-top:9px}.preview b{font-size:13px}.preview p{margin:4px 0 0;color:#475467;font-size:13px;line-height:1.45}.status{min-height:22px;color:var(--muted);font-size:13px}.status.bad{color:var(--risk)}.status.good{color:var(--green)}
    .smartPanel{display:grid;gap:12px}.smartCard{border:1px solid var(--line);border-radius:8px;padding:14px;background:#fff;display:grid;gap:12px}.smartCard h3{margin:0;font-size:16px}.groupGrid,.presetGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.groupCard,.presetCard{border:1px solid var(--line);border-radius:8px;padding:10px;background:#fbfcff;display:grid;gap:8px}.presetCard.active{border-color:var(--brand);background:var(--brandSoft)}.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.tagChecks{display:flex;gap:8px;flex-wrap:wrap;color:var(--muted);font-size:12px}.miniInput{border:1px solid #d0d5dd;border-radius:8px;padding:8px 10px;min-width:0;flex:1}.barWeek{display:grid;gap:6px}.barRow{display:grid;grid-template-columns:36px 1fr;gap:8px;align-items:center;font-size:12px}.barTrack{position:relative;height:24px;background:#eef2f7;border-radius:5px;overflow:hidden}.barBlock{position:absolute;top:3px;height:18px;border-radius:4px;background:#6b5df6;color:white;text-align:center;font-size:11px;white-space:nowrap;overflow:hidden}
    .sourceEditorGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.sourceEditorItem{min-width:0;border:1px solid var(--line);border-radius:8px;background:#fbfcff;padding:10px;display:grid;gap:8px}.sourceEditorItem.off{opacity:.72}.sourceEditorItem .sourceTop{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:start}.sourceEditorItem b,.sourceEditorItem small{display:block;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sourceCardActions{display:flex;align-items:center;gap:6px}.sourceHealthButton{position:relative;display:inline-flex;align-items:center;justify-content:center;width:24px;min-width:24px;height:24px;padding:0;border:0;border-radius:0;background:transparent;box-shadow:none}.sourceHealthButton:hover,.sourceHealthButton:focus-visible{background:transparent;outline:0}.sourceHealthButton:focus-visible .sourceHealthLight{outline:2px solid var(--brand);outline-offset:3px}.sourceHealthLight{position:relative;display:block;width:13px;height:13px;border:2px solid #98a2b3;border-radius:50%;background:transparent;box-shadow:none}.sourceHealthLight::after{content:'';position:absolute;left:2px;bottom:-5px;width:5px;height:3px;border-radius:0 0 2px 2px;background:currentColor}.sourceHealthButton.pending .sourceHealthLight{color:#98a2b3}.sourceHealthButton.checking .sourceHealthLight{color:#a15c07;border-color:#f59e0b;background:transparent;animation:sourcePulse 1s infinite}.sourceHealthButton.valid .sourceHealthLight{color:#047857;border-color:#12b76a;background:transparent;box-shadow:none}.sourceHealthButton.invalid .sourceHealthLight{color:#b42318;border-color:#f04438;background:transparent;box-shadow:none}.sourceDeleteButton{min-height:30px;padding:0 8px;font-size:12px}.sourceToggles{display:flex;gap:10px;flex-wrap:wrap;color:var(--muted);font-size:12px;font-weight:850}.sourceToggles label{display:inline-flex;gap:5px;align-items:center;white-space:nowrap}.sourceFields{display:grid;grid-template-columns:minmax(0,1fr) 92px;gap:8px}.sourceFields .wide{grid-column:1/-1}.sourceEditorItem .tagChecks{gap:6px 8px}.tagOption{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;border:1px solid transparent;border-radius:6px;padding:3px 6px}@keyframes sourcePulse{50%{opacity:.45}}
    .presetButtons{display:flex;gap:7px;flex-wrap:wrap}.presetButtons button{background:#fff;border:1px solid #d0d5dd;color:var(--ink)}.presetButtons button.active{background:var(--brand);color:#fff;border-color:var(--brand)}.modulePanel{border:1px solid #dbe4f0;border-radius:8px;background:#fbfcff;padding:12px;display:grid;gap:12px}.moduleFields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.modulePreview{display:grid;gap:7px;max-height:260px;overflow:auto}.moduleLine{display:grid;grid-template-columns:28px minmax(0,1fr);gap:8px;border-bottom:1px solid #edf0f4;padding:6px 0;font-family:Consolas,"Microsoft YaHei",monospace;font-size:12px}.moduleLine span:first-child{color:var(--muted)}.inlineForm{border:1px dashed #cbd5e1;border-radius:8px;padding:10px;display:grid;gap:8px;background:#fbfcff}.hidden{display:none}.inputAction{display:grid;grid-template-columns:minmax(0,1fr) 38px;gap:6px;align-items:center}.iconBtn{min-height:38px;padding:0;border:1px solid #d0d5dd;background:#fff;color:var(--dark);font-size:18px}.latencyBadge{display:inline-flex;width:max-content;border-radius:999px;padding:4px 9px;color:#fff;font-size:12px;font-weight:900}.dialogBackdrop{position:fixed;inset:0;z-index:40;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(13,28,50,.32)}.dialogBackdrop.hidden{display:none}.dialogCard{width:min(420px,100%);border:1px solid var(--line);border-radius:8px;background:#fff;box-shadow:0 20px 60px rgba(13,28,50,.2);padding:16px;display:grid;gap:12px}.dialogCard h2{margin:0;font-size:17px}.dialogCard p{margin:0;color:var(--muted);font-size:13px}.dialogActions{display:flex;justify-content:flex-end;gap:8px}.profilePicker{display:grid;gap:7px;max-height:280px;overflow:auto}.profilePicker button{min-height:0;padding:10px;text-align:left;background:#fbfcff;border:1px solid var(--line);color:var(--ink);display:grid;gap:3px}.profilePicker button.active{border-color:var(--brand);background:var(--brandSoft)}.profilePicker small{color:var(--muted);font-weight:700}.taskPanel{border:1px solid var(--line);border-radius:8px;background:#fbfcff;padding:10px;display:grid;gap:8px}.taskPanel.hidden{display:none}.taskTop{display:flex;justify-content:space-between;align-items:center;gap:12px}.taskTop b{font-size:13px}.taskTop span{color:var(--muted);font-size:12px;font-weight:800}.taskTrack{height:7px;overflow:hidden;border-radius:4px;background:#e7edf7}.taskFill{height:100%;width:100%;border-radius:inherit;background:linear-gradient(90deg,#1f6bff 0%,#12b76a 50%,#f79009 100%);transform-origin:left;transition:width .25s ease}.taskPanel.running .taskFill{width:42%;animation:taskSweep 1.4s ease-in-out infinite}.taskPanel.success .taskFill{width:100%;background:#12b76a}.taskPanel.error .taskFill{width:100%;background:#f04438}.taskDetail{color:#475467;font-size:12px;line-height:1.5}.taskFailures{margin:0;padding-left:18px;color:#b42318;font-size:12px;line-height:1.45}@keyframes taskSweep{0%{transform:translateX(-110%)}100%{transform:translateX(240%)}}
    .sourceEditorItem .sourceTop>.sourceCardActions{grid-column:2;grid-row:1}.sourceEditorItem .sourceTop>div:not(.sourceCardActions){grid-column:1}.sourceEditorItem .sourceTop>.sourceToggles{grid-row:2}.runtimeLogs{display:grid;gap:7px;max-height:310px;overflow:auto}.runtimeLog{border:1px solid var(--line);border-left:3px solid #98a2b3;border-radius:6px;padding:8px;background:#fff;display:grid;gap:3px}.runtimeLog.error{border-left-color:#f04438}.runtimeLog.warning{border-left-color:#f79009}.runtimeLog b{font-size:12px}.runtimeLog small{color:var(--muted);line-height:1.4;overflow-wrap:anywhere}.runtimeLog .logMeta{font-size:11px;color:#667085}
    @media(max-width:1200px){.layout{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.top{display:grid}.split{grid-template-columns:1fr}.editor{min-height:420px}}
    @media(max-width:900px){.sourceEditorGrid{grid-template-columns:1fr}}
  </style>
</head>
<body>
  <main class="shell">
    <header class="top">
      <div class="brand">
        <small>AiYX DATA TECH · CONFIG CENTER</small>
        <h1>可视化配置中心</h1>
        <p>数据源、关键词、推送时间线、大模型提示词、方案与默认配置统一管理。Copyright © 2026 AiYX DATA TECH.</p>
      </div>
      <div class="actions">
        <button class="ghost" onclick="loadAll()">读取配置</button>
        <button id="lockBtn" class="locked" onclick="toggleLock()">锁定编辑</button>
        <button class="ghost" onclick="loadDefaultFile()">加载默认</button>
        <button class="ghost" onclick="openLoadProfileDialog()">读取方案</button>
        <button class="ghost" onclick="openSaveProfileDialog()">保存方案</button>
        <button class="ghost" onclick="copyActive()">复制</button>
        <button class="green" onclick="saveActive()">保存配置</button>
        <button class="orange" onclick="saveAndRun()">SAVE & RUN</button>
        <button class="green" onclick="openFullLogViewer()">运行日志</button>
        <button class="ghost" onclick="location.href='http://127.0.0.1:15179/'">返回前端</button>
      </div>
    </header>

    <section class="metrics">
      <div class="metric"><span>配置文件</span><strong id="mFiles">-</strong></div>
      <div class="metric"><span>数据源</span><strong id="mSources">-</strong></div>
      <div class="metric"><span>启用源</span><strong id="mEnabled">-</strong></div>
      <div class="metric"><span>入库内容</span><strong id="mArticles">-</strong></div>
      <div class="metric"><span>高风险</span><strong id="mRisk">-</strong></div>
    </section>

    <section class="layout">
      <aside class="panel">
        <div class="head"><h2>主要文件</h2><span id="fileStatus" class="status"></span></div>
        <div class="body">
          <div id="fileTabs" class="tabs"></div>
          <div>
            <h2 style="font-size:16px;margin:6px 0 10px">方案配置</h2>
            <div class="profileList" id="profileList"></div>
          </div>
        </div>
      </aside>

      <section class="panel">
        <div class="head">
          <h2 id="activeTitle">配置编辑</h2>
          <span id="activeMeta" class="status"></span>
        </div>
        <div class="body">
          <div class="editorTools">
            <button class="ghost" onclick="loadActive()">重新读取</button>
            <button class="ghost" onclick="loadDefaultFile()">加载默认到当前文件</button>
            <button class="primary" onclick="applyToRuntime()">APPLY 应用同步</button>
          </div>
          <section id="taskPanel" class="taskPanel hidden" aria-live="polite">
            <div class="taskTop"><b id="taskTitle">执行任务</b><span id="taskPhase"></span></div>
            <div class="taskTrack"><div id="taskFill" class="taskFill"></div></div>
            <div id="taskDetail" class="taskDetail"></div>
            <ul id="taskFailures" class="taskFailures hidden"></ul>
          </section>
          <textarea id="fileEditor" class="editor" spellcheck="false" oninput="updateActiveContent()"></textarea>
          <div id="status" class="status"></div>
          <div id="smartPanel" class="smartPanel"></div>
        </div>
      </section>

      <aside class="panel">
        <div class="head"><h2>配置功能</h2><span id="lockStatus" class="status"></span></div>
        <div class="body">
          <section class="form">
            <h2 style="font-size:16px;margin:0">大模型配置</h2>
            <label>AI 角色<select id="aiRole" class="field" onchange="renderRuntimePanels()"><option value="backend">后台采集/分析/报告 AI</option><option value="frontend">前端交互 AI</option></select></label>
            <label>SOUL 设计<input id="aiSoul" class="field" /></label>
            <label>Provider<select id="aiProvider" class="field" onchange="selectProvider()"></select></label>
            <div class="actions"><button class="ghost" onclick="toggleCustomProvider()">自定义</button></div>
            <label>API Base<div class="inputAction"><input id="aiBase" class="field" /><button class="iconBtn" onclick="checkAI()" title="检测 API Base 与 API Key 连接">⟳</button></div></label>
            <span id="latencyBadge" class="latencyBadge hidden"></span>
            <label>Model<div class="inputAction"><select id="aiModel" class="field"></select><button class="iconBtn" onclick="loadModels()" title="读取可调用模型列表">⟳</button></div></label>
            <label>API Key<input id="aiKey" class="field" type="password" placeholder="只保存到 config/.env，不写入 YAML" /></label>
            <label>Timeout<input id="aiTimeout" class="field" type="number" /></label>
            <div id="customProvider" class="inlineForm hidden">
              <input id="customProviderName" class="field" placeholder="自定义名称，不能重复">
              <input id="customProviderBase" class="field" placeholder="API Base URL">
              <input id="customProviderModels" class="field" placeholder="模型 ID，多个用逗号分隔">
              <button class="ghost" onclick="saveCustomProvider()">保存自定义 Provider</button>
            </div>
            <div class="actions"><button class="ghost" onclick="saveAISettings()">保存大模型</button></div>
            <div id="aiStatus" class="status"></div>
          </section>

          <section class="form">
            <h2 style="font-size:16px;margin:0">推送配置</h2>
            <div id="timelinePreview" class="kv"></div>
          </section>

          <section class="form">
            <h2 style="font-size:16px;margin:0">最新内容</h2>
            <div id="articlePreview" class="previewList"></div>
          </section>
          <section class="form">
            <div class="row"><h2 style="font-size:16px;margin:0">最新运行日志</h2><button class="ghost" onclick="loadRuntimeLogs()">刷新</button></div>
            <div id="runtimeLogs" class="runtimeLogs"><span class="status">正在读取运行日志...</span></div>
          </section>
        </div>
      </aside>
    </section>
  </main>
  <div id="saveProfileDialog" class="dialogBackdrop hidden" role="dialog" aria-modal="true" aria-labelledby="saveProfileTitle">
    <section class="dialogCard">
      <div><h2 id="saveProfileTitle">保存方案</h2><p>方案会保存当前编辑区的全部配置文件。</p></div>
      <input id="saveProfileName" class="field" maxlength="64" placeholder="方案名称">
      <div class="dialogActions"><button class="ghost" type="button" onclick="closeSaveProfileDialog()">取消</button><button class="green" type="button" onclick="saveProfile()">确认保存</button></div>
    </section>
  </div>
  <div id="loadProfileDialog" class="dialogBackdrop hidden" role="dialog" aria-modal="true" aria-labelledby="loadProfileTitle">
    <section class="dialogCard">
      <div><h2 id="loadProfileTitle">读取方案</h2><p>选择方案后会自动载入其全部配置到编辑区，点击 APPLY 应用同步后生效。</p></div>
      <div id="profilePicker" class="profilePicker"></div>
      <div class="dialogActions"><button class="ghost" type="button" onclick="closeLoadProfileDialog()">取消</button></div>
    </section>
  </div>

  <div id="fullLogDialog" class="dialogBackdrop hidden" role="dialog" aria-modal="true" aria-labelledby="fullLogTitle">
    <section class="dialogCard" style="max-width:90vw;width:1200px;max-height:85vh;display:grid;grid-template-rows:auto auto 1fr auto;gap:12px">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <h2 id="fullLogTitle">运行日志 / Runtime Logs</h2>
        <button class="ghost" type="button" onclick="closeFullLogViewer()" style="min-height:32px;padding:0 12px">✕ 关闭</button>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        <label style="display:flex;gap:6px;align-items:center;font-size:13px;color:var(--muted)">
          <span>选择日期:</span>
          <select id="logDateSelector" class="field" style="width:auto;min-width:180px" onchange="switchFullLogDate(this.value)">
            <option value="current">当前运行日志</option>
          </select>
        </label>
        <button class="ghost" onclick="refreshFullLogs()" style="min-height:32px;padding:0 12px">刷新</button>
        <button class="green" onclick="downloadFullLogs()" style="min-height:32px;padding:0 12px">下载日志</button>
        <div style="display:flex;gap:6px;align-items:center;margin-left:auto">
          <input type="text" id="logSearchInput" class="field" placeholder="搜索日志内容..." style="width:200px;min-height:32px;padding:6px 10px" onkeydown="if(event.key==='Enter')searchLogs()">
          <button class="ghost" onclick="searchLogs()" style="min-height:32px;padding:0 12px">🔍 搜索</button>
          <button class="ghost" onclick="clearLogSearch()" style="min-height:32px;padding:0 12px">✕ 清除</button>
          <label style="display:flex;gap:6px;align-items:center;font-size:12px">
            <input type="checkbox" id="autoScrollCheckbox" checked>
            <span>自动滚动</span>
          </label>
        </div>
      </div>
      <div style="overflow:hidden;background:#1a1a1a;border-radius:8px;padding:12px;position:relative">
        <div id="logSearchStatus" style="display:none;margin-bottom:8px;padding:6px 10px;background:rgba(31,107,255,0.1);border:1px solid rgba(31,107,255,0.3);border-radius:6px;color:#1f6bff;font-size:12px"></div>
        <pre id="fullLogContent" style="margin:0;height:100%;overflow:auto;color:#4ade80;font-family:Consolas,monospace;font-size:13px;line-height:1.6;white-space:pre-wrap">加载中...</pre>
      </div>
      <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--muted)">
        <span id="fullLogInfo">日志行数: 0 | 大小: 0 KB</span>
        <span id="fullLogUpdateTime">最后更新: --</span>
      </div>
    </section>
  </div>

  <script>
    const $ = (id) => document.getElementById(id);
    const state = {
      files: [],
      contents: {},
      active: 'config',
      databaseConnection: {status: 'pending'},
      runtime: null,
      overview: null,
      profiles: [],
      latest: [],
      aiProviders: [],
      sourceConnections: {},
      configModule: 1,
      locked: true,
      dirty: false
    };
    let manualTags = [];
    const sourceTagAliases = {'餐饮美食': '餐饮', '餐饮美食餐饮': '餐饮'};
    const configModules = [
      {index: 1, section: '1.', title: '基础设置', note: '应用时区、版本提示等全局基础项。', fields: [['时区','timezone','text'], ['版本提示','show_version_update','bool']]},
      {index: 2, section: '1.5', title: '调度系统', note: '控制定时采集、分析和推送使用的预设。', fields: [['启用调度','enabled','bool'], ['调度预设','preset','text']]},
      {index: 3, section: '2.', title: '热榜平台', note: '控制热榜平台抓取开关和平台清单。', fields: [['启用热榜抓取','enabled','bool']]},
      {index: 4, section: '3.', title: 'RSS订阅', note: '控制 RSS 抓取、新鲜度和订阅源列表。', fields: [['启用RSS抓取','enabled','bool'], ['默认条数','default_max_items','number'], ['最大天数','max_age_days','number']]},
      {index: 5, section: '4.', title: '报告模式', note: '控制报告生成模式、分组维度和排序阈值。', fields: [['报告模式','mode','text'], ['展示维度','display_mode','text'], ['排名阈值','rank_threshold','number'], ['单关键词数量','max_news_per_keyword','number']]},
      {index: 6, section: '5.', title: '推送内容', note: '控制推送区域、独立平台、RSS 白名单和展示数量。', fields: [['最大条数','max_items','number']]},
      {index: 7, section: '6.', title: '通知渠道', note: '控制飞书、钉钉、企微、Telegram、邮件等通知通道。', fields: [['启用通知','enabled','bool'], ['消息类型','msg_type','text']]},
      {index: 8, section: '8.', title: 'AI模型配置', note: '控制后台 AI 模型、Base URL、超时和生成参数；API Key 请在右侧写入 .env。', fields: [['模型','model','text'], ['API Base','api_base','text'], ['超时','timeout','number'], ['温度','temperature','number'], ['最大Token','max_tokens','number'], ['重试次数','num_retries','number']]},
      {index: 9, section: '9.', title: 'AI分析', note: '控制 AI 分析开关、提示词、分析范围和语言。', fields: [['启用分析','enabled','bool'], ['语言','language','text'], ['提示词文件','prompt_file','text'], ['分析模式','mode','text'], ['最大分析数','max_news_for_analysis','number'], ['包含RSS','include_rss','bool'], ['包含独立源','include_standalone','bool'], ['包含排名轨迹','include_rank_timeline','bool']]},
      {index: 10, section: '10.', title: 'AI翻译', note: '控制翻译开关、翻译语言和翻译提示词文件。', fields: [['启用翻译','enabled','bool'], ['语言','language','text'], ['提示词文件','prompt_file','text']]},
      {index: 11, section: '11.', title: '高级设置', note: '控制调试、版本检查、请求间隔、权重和批量发送参数。', fields: [['调试模式','debug','bool'], ['版本检查URL','version_check_url','text'], ['请求间隔','request_interval','number'], ['RSS超时','timeout','number'], ['排名权重','rank','number'], ['频率权重','frequency','number'], ['热度权重','hotness','number'], ['批量间隔','batch_send_interval','number']]}
    ];
    async function requestJson(url, options) {
      const response = await fetch(url, options);
      if (!response.ok) throw new Error(await response.text());
      return response.json();
    }

    function setTaskState({title, phase, detail, tone = 'running', failures = []}) {
      const panel = $('taskPanel');
      panel.className = `taskPanel ${tone}`;
      $('taskTitle').textContent = title || '执行任务';
      $('taskPhase').textContent = phase || '';
      $('taskDetail').textContent = detail || '';
      const list = $('taskFailures');
      list.innerHTML = failures.map((item) => `<li>${escapeHtml(item)}</li>`).join('');
      list.classList.toggle('hidden', !failures.length);
    }

    function clearTaskState() {
      $('taskPanel').className = 'taskPanel hidden';
      $('taskFailures').innerHTML = '';
    }

    async function loadAll() {
      setStatus('读取配置中...');
      const [files, runtime, overview, profiles, summary, aiProviders] = await Promise.all([
        requestJson('/config-files'),
        requestJson('/settings/runtime'),
        requestJson('/overview'),
        requestJson('/api/profiles/list'),
        requestJson('/api/report/latest_summary'),
        requestJson('/api/ai-providers')
      ]);
      state.files = files.files;
      state.runtime = runtime;
      manualTags = [...new Set((runtime.sources || []).flatMap((source) =>
        (source.tags || []).filter((tag) => tag && tag !== fixedTagForSource(source))
      ))];
      state.overview = overview;
      state.profiles = profiles.profiles || [];
      state.latest = summary.latest || [];
      state.aiProviders = aiProviders.providers || [];
      refreshSourceConnections();
      await Promise.all(state.files.map(async (file) => {
        const loaded = await requestJson('/api/load?file=' + encodeURIComponent(file.key));
        state.contents[file.key] = loaded.content || '';
        file.updated_at = loaded.updated_at || file.updated_at || '';
      }));
      if (!state.files.some((file) => file.key === state.active)) state.active = state.files[0]?.key || 'sources';
      renderAll();
      await loadRuntimeLogs();
      setStatus('配置已读取');
    }

    function renderAll() {
      renderMetrics();
      renderTabs();
      renderEditor();
      renderProfiles();
      renderRuntimePanels();
      applyLockState();
    }

    function renderMetrics() {
      $('mFiles').textContent = state.files.length;
      $('mSources').textContent = state.runtime?.sources?.length || 0;
      $('mEnabled').textContent = (state.runtime?.sources || []).filter((source) => source.enabled).length;
      $('mArticles').textContent = state.overview?.articles || 0;
      $('mRisk').textContent = state.overview?.high_risk || 0;
    }

    function renderTabs() {
      $('fileTabs').innerHTML = state.files.map((file) => `
        <button class="tab ${file.key === state.active ? 'active' : ''}" onclick="activateFile('${file.key}')">
          <b>${escapeHtml(file.label)}</b>
          <small>${escapeHtml(file.filename)} · ${file.updated_at || '未保存'}</small>
          <span><span class="pill ${file.exists ? 'ok' : 'warn'}">${file.exists ? '已存在' : '缺失'}</span>${file.default_exists ? ' <span class="pill">默认</span>' : ''}</span>
        </button>
      `).join('');
      $('fileStatus').textContent = state.locked ? '默认锁定' : '可编辑';
    }

    function activateFile(key) {
      state.active = key;
      renderTabs();
      renderEditor();
    }

    function renderEditor() {
      const file = activeFileMeta();
      $('activeTitle').textContent = file ? file.label : '配置编辑';
      $('activeMeta').textContent = file ? `${file.filename} · ${file.updated_at || '未保存'}` : '';
      $('fileEditor').value = state.contents[state.active] || '';
      renderSmartPanel();
    }

    function renderProfiles() {
      $('profileList').innerHTML = state.profiles.length ? state.profiles.map((profile) => `
        <button class="tab" onclick="loadProfile('${escapeAttr(profile.name)}')">
          <b>${escapeHtml(profile.name)}</b>
          <small>${escapeHtml(profile.updated_at || '')}</small>
        </button>
      `).join('') : '<span class="status">暂无方案，保存后会显示在这里。</span>';
    }

    function renderRuntimePanels() {
      const role = $('aiRole')?.value || 'backend';
      const ai = state.runtime?.ai_roles?.[role] || state.runtime?.ai_report || {};
      $('aiRole').value = role;
      $('aiSoul').value = ai.soul || '';
      $('aiProvider').innerHTML = state.aiProviders.map((provider) => `<option value="${escapeAttr(provider.name)}">${escapeHtml(provider.name)}</option>`).join('');
      const matched = state.aiProviders.find((provider) => provider.name === ai.provider) || state.aiProviders.find((provider) => provider.api_base === ai.api_base) || state.aiProviders[0];
      if (matched) $('aiProvider').value = matched.name;
      renderModelOptions(matched, ai.model || '');
      $('aiBase').value = ai.api_base || matched?.api_base || '';
      $('aiKey').value = '';
      $('aiKey').placeholder = ai.key_hint ? `已设置：${ai.key_hint}` : '只保存到 config/.env，不写入 YAML';
      $('aiTimeout').value = ai.timeout || 30;
      $('aiStatus').textContent = ai.has_api_key ? '已配置 API Key' : '未检测到 API Key';
      $('aiStatus').className = 'status ' + (ai.has_api_key ? 'good' : 'bad');
      setLatency(null);
      $('timelinePreview').innerHTML = renderTimelinePreview();

      $('articlePreview').innerHTML = state.latest.length ? state.latest.slice(0, 8).map((article) => `
        <div class="preview"><b>${escapeHtml(article.title || '')}</b><p>${escapeHtml(article.platform || '')} · 阅读 ${article.read_count || 0} · 评论 ${article.comment_count || 0}</p></div>
      `).join('') : '<span class="status">暂无最新内容。</span>';
    }

    async function loadRuntimeLogs() {
      const container = $('runtimeLogs');
      if (!container) return;
      try {
        const logs = await requestJson('/api/runtime-logs?limit=40');
        container.innerHTML = logs.length ? logs.map((item) => {
          const level = String(item.level || 'INFO').toUpperCase();
          const isError = ['ERROR', 'CRITICAL'].includes(level);
          const isWarning = ['WARN', 'WARNING'].includes(level);
          const color = isError ? '#ef4444' : isWarning ? '#f59e0b' : '#10b981';

          // 格式化时间
          const timestamp = item.created_at || '';
          const message = item.message || '';

          // 构建日志行：时间 [级别] 消息
          const logLine = `${timestamp} [${level}] ${message}`;

          return `<div style="padding:6px 8px;border-left:3px solid ${color};margin-bottom:4px;background:rgba(0,0,0,0.02);border-radius:4px"><code style="color:${color};font-size:12px;line-height:1.5;font-family:Consolas,monospace">${escapeHtml(logLine)}</code></div>`;
        }).join('') : '<span class="status">暂无运行日志。</span>';
      } catch (error) {
        container.innerHTML = '<span class="status bad">运行日志读取失败。</span>';
      }
    }

    function renderSmartPanel() {
      const panel = $('smartPanel');
      if (!panel) return;
      if (state.active === 'frequency') {
        panel.innerHTML = renderDatabaseConfigPanel();
      } else if (state.active === 'timeline') {
        panel.innerHTML = renderTimelineEditor();
      } else if (state.active === 'sources') {
        panel.innerHTML = renderSourcesEditor();
      } else if (state.active === 'config') {
        panel.innerHTML = renderConfigModules();
      } else {
        panel.innerHTML = '';
      }
      applyLockState();
    }

    function renderDatabaseConfigPanel() {
      const database = state.runtime?.cloud_database || {};
      const status = state.databaseConnection?.status || 'pending';
      const statusText = status === 'valid' ? '连接可用' : status === 'invalid' ? '连接失败' : status === 'checking' ? '验证中' : '未验证';
      return `
        <section class="smartCard">
          <div class="row"><h3>数据库配置</h3><button class="sourceHealthButton ${status}" onclick="checkCloudDatabase()" title="验证数据库连接"><span class="sourceHealthLight"></span></button><span class="status">${statusText}；当前业务运行库：SQLite</span></div>
          <div class="status">支持 Supabase、Neon、云厂商 PostgreSQL 或自建 PostgreSQL。保存档案和验证连接不会切换当前业务库。</div>
          <label>服务商<select id="databaseProvider" class="field"><option value="supabase">Supabase</option><option value="custom">其他 PostgreSQL 服务</option></select></label>
          <label>完整连接串<input id="databaseUrl" class="field" type="password" placeholder="${escapeAttr(database.connection_hint || 'postgresql://user:password@host:5432/postgres')}" /></label>
          <div class="split">
            <label>主机<input id="databaseHost" class="field" value="${escapeAttr(database.host || '')}" placeholder="aws-region.pooler.supabase.com" /></label>
            <label>端口<input id="databasePort" class="field" type="number" value="${escapeAttr(database.port || '5432')}" /></label>
            <label>数据库<input id="databaseName" class="field" value="${escapeAttr(database.database || 'postgres')}" /></label>
            <label>用户名<input id="databaseUsername" class="field" value="${escapeAttr(database.username || '')}" /></label>
            <label>密码<input id="databasePassword" class="field" type="password" placeholder="仅保存到 config/.env" /></label>
            <label>SSL<select id="databaseSslmode" class="field"><option value="require">require</option><option value="verify-full">verify-full</option><option value="disable">disable</option></select></label>
          </div>
          <label>建议连接池大小<input id="databasePoolSize" class="field" type="number" value="${escapeAttr(database.pool_size || '5')}" min="1" /></label>
          <div class="actions"><button class="ghost" onclick="checkCloudDatabase()">验证连接</button><button class="green" onclick="saveCloudDatabase()">保存数据库配置</button><button class="orange" onclick="backupDatabase()">备份数据</button></div>
          <div id="databaseStatus" class="status"></div>
        </section>`;
    }

    function renderFrequencyEditor() {
      const parsed = parseFrequency(state.contents.frequency || '');
      const frequencyTags = [...new Set(parsed.groups.flatMap((group) => group.tags))];
      const selectableTags = [...new Set([...manualTags, ...frequencyTags])];
      const groups = parsed.groups.slice(0, 12).map((group, index) => `
        <div class="groupCard">
          <div class="row"><span class="pill hot">#${index + 1}</span><b>${escapeHtml(group.name)}</b><button class="danger" onclick="deleteFrequencyGroup('${escapeAttr(group.name)}')">删除</button></div>
          <div class="chips">${group.tags.map((tag) => `<span class="pill ${tagClass(tag)}">${escapeHtml(tag)}</span>`).join('') || '<span class="status">未设置标签</span>'}</div>
          <div class="chips">${group.keywords.slice(0, 12).map((word) => `<span class="pill">${escapeHtml(word)} <button onclick="removeKeyword('${escapeAttr(group.name)}','${escapeAttr(word)}')">×</button></span>`).join('')}</div>
          <div class="row"><input class="miniInput" id="kw-${index}" placeholder="+必含词 或 /正则词/" onkeydown="if(event.key==='Enter')addKeyword('${escapeAttr(group.name)}',this.value,this)"><button class="ghost" onclick="addKeyword('${escapeAttr(group.name)}',$('kw-${index}').value,$('kw-${index}'))">添加关键词</button></div>
          <div class="tagChecks">${selectableTags.map((tag) => `<label class="tagOption ${tagClass(tag)}"><input type="checkbox" ${group.tags.includes(tag) ? 'checked' : ''} onchange="toggleFrequencyTag('${escapeAttr(group.name)}','${escapeAttr(tag)}',this.checked)"> ${escapeHtml(tag)}</label>`).join('')}</div>
        </div>
      `).join('');
      return `
        <section class="smartCard">
          <div class="row"><h3>频率词编辑</h3><button class="ghost" onclick="normalizeFrequency()">整理格式</button><button class="ghost" onclick="addFrequencyGroup()">添加组</button></div>
          <div class="row"><input id="globalFilterInput" class="miniInput" placeholder="/过滤词|正则/，回车添加到 GLOBAL_FILTER" onkeydown="if(event.key==='Enter')addGlobalFilter(this.value,this)"><button class="ghost" onclick="addGlobalFilter($('globalFilterInput').value,$('globalFilterInput'))">添加全局过滤词</button></div>
          <div class="chips">${parsed.filters.map((item) => `<span class="pill warn">${escapeHtml(item)} <button onclick="removeGlobalFilter('${escapeAttr(item)}')">×</button></span>`).join('')}</div>
          <div class="groupGrid">${groups || '<span class="status">未识别到关键词组。</span>'}</div>
        </section>`;
    }

    function renderSourcesEditor() {
      const sources = state.runtime?.sources || [];
      const hotlists = sources.filter((source) => source.type === 'hotlist');
      const rss = sources.filter((source) => source.type === 'rss');
      return `
        <section class="smartCard">
          <div class="row">
            <h3>运行数据源配置</h3>
            <span class="status">启用控制 AI 采集/分析读取；前端展示只控制看板可见性。</span>
          </div>
          ${renderSourceGroup('热榜平台', hotlists)}
          ${renderSourceGroup('RSS 源', rss, true)}
        </section>`;
    }

    function renderSourceGroup(title, sources, allowCreate = false) {
      return `
        <div class="modulePanel">
          <div class="row"><h3>${escapeHtml(title)}</h3><span class="status">${sources.length} 个</span></div>
          <div class="sourceEditorGrid">${sources.map(renderSourceEditorItem).join('') || '<span class="status">暂无数据源</span>'}</div>
          ${allowCreate ? renderRssCreateForm() : ''}
        </div>`;
    }

    function renderRssCreateForm() {
      return `
        <section class="inlineForm">
          <div class="row"><h3>添加 RSS 源</h3><span class="status">确认后加入当前采集配置</span></div>
          <div class="sourceFields">
            <input id="rssCreateName" class="field" placeholder="RSS 名称">
            <input id="rssCreateMaxItems" class="field" type="number" value="50" min="1" placeholder="最大条数">
            <input id="rssCreateUrl" class="field wide" type="url" placeholder="https://example.com/feed.xml">
            <input id="rssCreateId" class="field" placeholder="唯一 ID（留空自动生成）">
            <input id="rssCreateTags" class="field" value="其他" placeholder="业务标签，用逗号分隔">
          </div>
          <div class="actions"><button class="green" onclick="addRssSource()">确认加入采集</button></div>
        </section>`;
    }

    function renderSourceEditorItem(source) {
      const fixedTag = source.type === 'hotlist' ? '热榜' : source.type === 'rss' ? 'RSS源' : '';
      const businessTags = (source.tags || []).filter((tag) => tag && tag !== fixedTag);
      const connection = state.sourceConnections[source.id] || {status: 'pending'};
      const connectionTitles = {
        pending: '尚未验证连接，点击重新检测',
        checking: '正在验证数据源连接',
        valid: `连接有效${connection.latency_ms === undefined ? '' : `，${connection.latency_ms} ms`}，点击重新检测`,
        invalid: `无法连接${connection.message ? `：${connection.message}` : ''}，点击重新检测`
      };
      return `
        <div class="sourceEditorItem ${source.enabled ? '' : 'off'}">
          <div class="sourceTop">
            <div class="sourceCardActions">
              <button class="sourceHealthButton ${connection.status}" type="button" onclick="checkSourceConnection('${escapeAttr(source.id)}')" title="${escapeAttr(connectionTitles[connection.status] || connectionTitles.pending)}" aria-label="${escapeAttr(connectionTitles[connection.status] || connectionTitles.pending)}"><span class="sourceHealthLight"></span></button>
              <button class="danger sourceDeleteButton" type="button" onclick="deleteSource('${escapeAttr(source.id)}')">删除</button>
            </div>
            <div>
              <b>${escapeHtml(source.name)}</b>
              <small>${escapeHtml(source.id)} · ${escapeHtml(source.platform || source.type)} · AI 可读取</small>
            </div>
            <div class="sourceToggles">
              <label><input type="checkbox" ${source.enabled ? 'checked' : ''} onchange="updateSourceValue('${escapeAttr(source.id)}','enabled',this.checked)">启用采集/AI</label>
              <label><input type="checkbox" ${source.show_frontend === false ? '' : 'checked'} onchange="updateSourceValue('${escapeAttr(source.id)}','show_frontend',this.checked)">前端展示</label>
            </div>
          </div>
          <div class="sourceFields">
            <input class="field" value="${escapeAttr(source.name)}" onchange="updateSourceValue('${escapeAttr(source.id)}','name',this.value)" placeholder="名称">
            <input class="field" type="number" value="${escapeAttr(source.max_items || 50)}" onchange="updateSourceValue('${escapeAttr(source.id)}','max_items',Number(this.value)||0)" placeholder="最大条数">
            ${source.type === 'rss' ? `<input class="field wide" value="${escapeAttr(source.url || '')}" onchange="updateSourceValue('${escapeAttr(source.id)}','url',this.value)" placeholder="RSS URL">` : ''}
            <input class="field wide" value="${escapeAttr(businessTags.join(','))}" onchange="updateSourceTags('${escapeAttr(source.id)}',this.value)" placeholder="业务标签，用逗号分隔">
          </div>
          <div class="tagChecks">${manualTags.map((tag) => `<label class="tagOption ${tagClass(tag)}"><input type="checkbox" ${businessTags.includes(tag) ? 'checked' : ''} onchange="toggleSourceTag('${escapeAttr(source.id)}','${escapeAttr(tag)}',this.checked)"> ${escapeHtml(tag)}</label>`).join('')}</div>
        </div>`;
    }

    function updateSourceValue(id, key, value) {
      ensureUnlocked();
      const source = findRuntimeSource(id);
      if (!source) return;
      source[key] = value;
      syncSourcesContent();
    }

    function updateSourceTags(id, value) {
      ensureUnlocked();
      const source = findRuntimeSource(id);
      if (!source) return;
      source.tags = sourceTagsWithFixed(source, splitTags(value));
      syncSourcesContent();
    }

    function toggleSourceTag(id, tag, checked) {
      ensureUnlocked();
      const source = findRuntimeSource(id);
      if (!source) return;
      const fixed = fixedTagForSource(source);
      let tags = (source.tags || []).filter((item) => item && item !== fixed);
      tags = checked ? [...new Set([...tags, tag])] : tags.filter((item) => item !== tag);
      source.tags = sourceTagsWithFixed(source, tags);
      syncSourcesContent();
    }

    function findRuntimeSource(id) {
      return (state.runtime?.sources || []).find((source) => source.id === id);
    }

    async function checkSourceConnection(id) {
      const source = findRuntimeSource(id);
      if (!source) return;
      state.sourceConnections[id] = {status: 'checking'};
      renderSmartPanel();
      try {
        const result = await requestJson('/settings/source-connection', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({source_id: id, source: {id: source.id, type: source.type, url: source.url || ''}})
        });
        state.sourceConnections[id] = {
          status: result.valid ? 'valid' : 'invalid',
          latency_ms: result.latency_ms,
          message: result.message || ''
        };
      } catch (error) {
        state.sourceConnections[id] = {status: 'invalid', message: error.message || '连接验证失败'};
      }
      renderSmartPanel();
    }

    async function refreshSourceConnections() {
      const sources = state.runtime?.sources || [];
      state.sourceConnections = Object.fromEntries(sources.map((source) => [source.id, {status: 'pending'}]));
      if (state.active === 'sources') renderSmartPanel();
      for (let index = 0; index < sources.length; index += 3) {
        await Promise.all(sources.slice(index, index + 3).map((source) => checkSourceConnection(source.id)));
      }
    }

    function deleteSource(id) {
      ensureUnlocked();
      const source = findRuntimeSource(id);
      if (!source) return;
      if (!confirm(`确认删除数据源“${source.name}”吗？删除后请保存配置才会生效。`)) return;
      state.runtime.sources = state.runtime.sources.filter((item) => item.id !== id);
      delete state.sourceConnections[id];
      syncSourcesContent();
      setStatus(`数据源“${source.name}”已从编辑区删除，点击“保存配置”后生效。`, 'good');
    }

    function fixedTagForSource(source) {
      return source.type === 'hotlist' ? '热榜' : source.type === 'rss' ? 'RSS源' : '';
    }

    function sourceTagsWithFixed(source, tags) {
      const fixed = fixedTagForSource(source);
      return [...new Set([fixed, ...tags].filter(Boolean))];
    }

    function splitTags(value) {
      return String(value || '').split(/[，,]/).map((tag) => sourceTagAliases[tag.trim()] || tag.trim()).filter(Boolean);
    }

    function tagClass(tag) {
      return {
        '热榜': 'tag-hot',
        'RSS源': 'tag-hot',
        '地区': 'tag-region',
        '财经': 'tag-finance',
        '科技': 'tag-tech',
        '文旅': 'tag-culture',
        '教育': 'tag-education',
        '军事': 'tag-military',
        '国际': 'tag-international',
        '消费': 'tag-consumer',
        '餐饮': 'tag-food',
        '生活': 'tag-life',
        '其他': 'tag-other'
      }[tag] || 'tag-other';
    }

    function syncSourcesContent() {
      setEditorContent('sources', serializeSourcesYaml());
      renderSmartPanel();
      renderRuntimePanels();
      setStatus('数据源配置已更新到运行数据源编辑框，保存后生效');
    }

    function addRssSource() {
      ensureUnlocked();
      const name = $('rssCreateName').value.trim();
      const url = $('rssCreateUrl').value.trim();
      const requestedId = $('rssCreateId').value.trim();
      const maxItems = Number($('rssCreateMaxItems').value) || 50;
      if (!name || !url) throw new Error('请填写 RSS 名称和 RSS URL。');
      try {
        const parsed = new URL(url);
        if (!['http:', 'https:'].includes(parsed.protocol)) throw new Error('RSS URL 必须使用 HTTP 或 HTTPS。');
      } catch (error) {
        throw new Error('RSS URL 格式不正确。');
      }
      const id = requestedId || createRssSourceId(url);
      if (findRuntimeSource(id)) throw new Error(`数据源 ID 已存在：${id}`);
      if (!confirm(`确认将“${name}”加入 RSS 采集数据源吗？`)) return;
      state.runtime.sources.push({
        id,
        name,
        type: 'rss',
        platform: 'RSS',
        url,
        tags: sourceTagsWithFixed({type: 'rss'}, splitTags($('rssCreateTags').value)),
        enabled: true,
        show_frontend: true,
        max_items: maxItems
      });
      syncSourcesContent();
      setStatus(`RSS 源已加入编辑区：${name}。点击“保存配置”后开始采集。`, 'good');
    }

    function createRssSourceId(url) {
      const base = new URL(url).hostname.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'rss';
      let id = base;
      let index = 2;
      while (findRuntimeSource(id)) id = `${base}-${index++}`;
      return id;
    }
    function serializeSourcesYaml() {
      const current = state.contents.sources || '';
      const prefixMatch = current.match(/^[\s\S]*?(?=^sources:\s*$)/m);
      const prefix = prefixMatch ? prefixMatch[0].trimEnd() + '\n' : '';
      const body = (state.runtime?.sources || []).map(serializeSource).join('');
      return `${prefix}sources:\n${body}`;
    }

    function serializeSource(source) {
      const lines = [
        `- id: ${yamlValue(source.id)}`,
        `  name: ${yamlValue(source.name)}`,
        `  type: ${yamlValue(source.type)}`,
        `  platform: ${yamlValue(source.platform || '')}`,
        `  url: ${yamlValue(source.url || '')}`,
        `  tags:`,
        ...sourceTagsWithFixed(source, source.tags || []).map((tag) => `  - ${yamlValue(tag)}`),
        `  max_items: ${Number(source.max_items || 0)}`,
        `  enabled: ${source.enabled !== false}`,
        `  show_frontend: ${source.show_frontend !== false}`
      ];
      return `${lines.join('\n')}\n`;
    }

    function yamlValue(value) {
      const text = String(value ?? '');
      if (!text) return "''";
      if (/^[A-Za-z0-9_-]+$/.test(text)) return text;
      return JSON.stringify(text);
    }

    function currentSchedulePreset() {
      return ((state.contents.config || '').match(/preset:\s*["']?([^"'\n#]+)/) || [,'custom'])[1].trim();
    }

    function yamlLineValue(value) {
      return String(value || '').split('#')[0].trim().replace(/^["']|["']$/g, '');
    }

    function indentOf(line) {
      return (line.match(/^ */) || [''])[0].length;
    }

    function getYamlBlock(text, key, indent) {
      const lines = String(text || '').split(/\r?\n/);
      const start = lines.findIndex((line) => indentOf(line) === indent && line.trim() === `${key}:`);
      if (start < 0) return '';
      let end = lines.length;
      for (let index = start + 1; index < lines.length; index += 1) {
        const line = lines[index];
        if (line.trim() && !line.trim().startsWith('#') && indentOf(line) <= indent) {
          end = index;
          break;
        }
      }
      return lines.slice(start + 1, end).join('\n');
    }

    function getTimelinePresetBlock(timeline, preset) {
      if (preset === 'custom') return getYamlBlock(timeline, 'custom', 0);
      const presetsBlock = getYamlBlock(timeline, 'presets', 0);
      return getYamlBlock(presetsBlock, preset, 2);
    }

    function parseSimpleMap(blockName, block) {
      const section = findNestedSection(block, blockName);
      const values = {};
      for (const line of section.lines) {
        if (indentOf(line) !== section.indent + 2) continue;
        const match = line.trim().match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
        if (match) values[match[1]] = yamlLineValue(match[2]);
      }
      const once = findNestedSection(section.lines.join('\n'), 'once');
      if (once.lines.length) {
        values.once = {};
        for (const line of once.lines) {
          if (indentOf(line) !== once.indent + 2) continue;
          const match = line.trim().match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
          if (match) values.once[match[1]] = yamlLineValue(match[2]);
        }
      }
      return values;
    }

    function findNestedSection(block, name) {
      const lines = String(block || '').split(/\r?\n/);
      const start = lines.findIndex((line) => line.trim() === `${name}:`);
      if (start < 0) return {indent: 0, lines: []};
      const indent = indentOf(lines[start]);
      let end = lines.length;
      for (let index = start + 1; index < lines.length; index += 1) {
        const line = lines[index];
        if (line.trim() && !line.trim().startsWith('#') && indentOf(line) <= indent) {
          end = index;
          break;
        }
      }
      return {indent, lines: lines.slice(start + 1, end)};
    }

    function parseTimelineSchedule() {
      const timeline = state.contents.timeline || '';
      const preset = currentSchedulePreset();
      const block = getTimelinePresetBlock(timeline, preset);
      const defaultRules = parseSimpleMap('default', block);
      const periods = parseTimelinePeriods(block);
      const dayPlans = parseTimelineDayPlans(block);
      const weekMap = parseTimelineWeekMap(block);
      const name = yamlLineValue((block.match(/^\s*name:\s*(.*)$/m) || [,''])[1]) || preset;
      const description = yamlLineValue((block.match(/^\s*description:\s*(.*)$/m) || [,''])[1]);
      return {preset, name, description, defaultRules, periods, dayPlans, weekMap};
    }

    function parseTimelinePeriods(block) {
      const section = findNestedSection(block, 'periods');
      const periods = {};
      let current = null;
      let inOnce = false;
      for (const line of section.lines) {
        const indent = indentOf(line);
        const item = line.trim().match(/^([A-Za-z0-9_-]+):\s*(?:#.*)?$/);
        if (indent === section.indent + 2 && item) {
          current = item[1];
          periods[current] = {key: current};
          inOnce = false;
          continue;
        }
        if (!current) continue;
        if (inOnce && indent === section.indent + 6) {
          const onceProp = line.trim().match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
          if (onceProp) periods[current].once[onceProp[1]] = yamlLineValue(onceProp[2]);
          continue;
        }
        if (indent !== section.indent + 4) continue;
        const prop = line.trim().match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
        if (prop && prop[1] === 'once') {
          periods[current].once = {};
          inOnce = true;
          continue;
        }
        if (prop) {
          periods[current][prop[1]] = yamlLineValue(prop[2]);
          inOnce = false;
          continue;
        }
      }
      return periods;
    }

    function parseTimelineDayPlans(block) {
      const section = findNestedSection(block, 'day_plans');
      const plans = {};
      let current = null;
      for (const line of section.lines) {
        const indent = indentOf(line);
        const item = line.trim().match(/^([A-Za-z0-9_-]+):\s*(?:#.*)?$/);
        if (indent === section.indent + 2 && item) {
          current = item[1];
          plans[current] = [];
          continue;
        }
        if (!current || indent !== section.indent + 4) continue;
        const periods = line.trim().match(/^periods:\s*\[(.*)\]/);
        if (periods) plans[current] = periods[1].split(',').map((item) => yamlLineValue(item)).filter(Boolean);
      }
      return plans;
    }

    function parseTimelineWeekMap(block) {
      const section = findNestedSection(block, 'week_map');
      const map = {};
      for (const line of section.lines) {
        if (indentOf(line) !== section.indent + 2) continue;
        const match = line.trim().match(/^([1-7]):\s*(.*)$/);
        if (match) map[match[1]] = yamlLineValue(match[2]);
      }
      return map;
    }

    function parseNotificationChannels() {
      const config = state.contents.config || '';
      const notification = getYamlBlock(config, 'notification', 0);
      const enabled = !/^\s*enabled:\s*false\b/m.test(notification);
      const checks = {
        feishu: ['webhook_url'],
        dingtalk: ['webhook_url'],
        wework: ['webhook_url'],
        telegram: ['bot_token', 'chat_id'],
        email: ['from', 'password', 'to'],
        ntfy: ['topic'],
        bark: ['url'],
        slack: ['webhook_url'],
        generic_webhook: ['webhook_url']
      };
      const labels = {feishu: '飞书', dingtalk: '钉钉', wework: '企业微信', telegram: 'Telegram', email: '邮件', ntfy: 'ntfy', bark: 'Bark', slack: 'Slack', generic_webhook: 'Webhook'};
      const channelsBlock = findNestedSection(notification, 'channels').lines.join('\n');
      const configured = Object.keys(checks).filter((key) => {
        const block = getYamlBlock(channelsBlock, key, 4);
        return checks[key].every((field) => {
          const value = yamlLineValue((block.match(new RegExp(`^\\s*${field}:\\s*(.*)$`, 'm')) || [,''])[1]);
          return Boolean(value);
        });
      }).map((key) => labels[key]);
      return {enabled, configured};
    }

    function mergedTimelineRules(defaultRules, period) {
      return {...defaultRules, ...period, once: {...(defaultRules.once || {}), ...(period.once || {})}};
    }

    function reportModeLabel(value) {
      return {daily: '全天汇总', current: '当前榜单', incremental: '只推新增', follow_report: '跟随报告模式'}[value] || value || '当前榜单';
    }

    function actionSummary(rules, channels) {
      if (rules.push === 'false') return '不推送';
      if (!channels.enabled) return '推送关闭';
      if (!channels.configured.length) return '未配置渠道';
      return `渠道：${channels.configured.join('、')}`;
    }

    function timelineSlotHtml(period, rules, channels) {
      const time = period.start && period.end ? `${period.start}-${period.end}` : '全天';
      const once = rules.once?.push === 'true' ? '，窗口内一次' : '';
      return `<div class="timelineSlot"><strong>${escapeHtml(time)} ${escapeHtml(period.name || period.key || '默认节点')}</strong><span>${escapeHtml(actionSummary(rules, channels))}${once} · ${escapeHtml(reportModeLabel(rules.report_mode))} · AI分析：${rules.analyze === 'true' ? '是' : '否'}</span></div>`;
    }

    function compactDayRanges(days) {
      const names = ['周一','周二','周三','周四','周五','周六','周日'];
      return days.map((day) => names[Number(day) - 1]).join('、');
    }

    function renderTimelinePreview() {
      const schedule = parseTimelineSchedule();
      const channels = parseNotificationChannels();
      if (!schedule.preset || !schedule.name) return '<span class="status">时间线/推送配置为空。</span>';
      const groups = new Map();
      for (const day of ['1','2','3','4','5','6','7']) {
        const plan = schedule.weekMap[day] || 'all_day';
        const keys = schedule.dayPlans[plan] || [];
        const groupKey = `${plan}:${keys.join(',')}`;
        if (!groups.has(groupKey)) groups.set(groupKey, {plan, keys, days: []});
        groups.get(groupKey).days.push(day);
      }
      const defaultRules = schedule.defaultRules || {};
      const defaultSlot = timelineSlotHtml({name: defaultRules.push === 'true' ? '默认推送' : '默认静默'}, defaultRules, channels);
      const dayHtml = [...groups.values()].map((group) => {
        const slots = group.keys
          .map((key) => schedule.periods[key] ? timelineSlotHtml(schedule.periods[key], mergedTimelineRules(defaultRules, schedule.periods[key]), channels) : '')
          .filter(Boolean)
          .join('') || defaultSlot;
        return `<div class="timelineDay"><b>${escapeHtml(compactDayRanges(group.days))} · ${escapeHtml(group.plan)}</b>${slots}</div>`;
      }).join('');
      const channelText = channels.enabled ? (channels.configured.length ? channels.configured.join('、') : '未配置渠道') : '通知总开关关闭';
      return `<div class="timelineSummary"><div class="summaryTop"><b>${escapeHtml(schedule.name)}（${escapeHtml(schedule.preset)}）</b><small>${escapeHtml(schedule.description || '按当前时间线配置执行')}</small><span class="pill ${channels.configured.length ? 'ok' : 'warn'}">渠道：${escapeHtml(channelText)}</span></div>${dayHtml}</div>`;
    }

    function renderDayPlanChecks() {
      const plans = Object.keys(parseTimelineSchedule().dayPlans);
      return (plans.length ? plans : ['workday', 'weekend']).map((name) => `<label><input type="checkbox" name="tlPlan" value="${escapeAttr(name)}" checked> ${escapeHtml(name)}</label>`).join('');
    }

    function renderTimelineEditor() {
      const timeline = state.contents.timeline || '';
      const current = currentSchedulePreset();
      const names = [...timeline.matchAll(/^  ([a-zA-Z0-9_-]+):\s*$/gm)].map((match) => match[1]).filter((name) => !['default','periods','day_plans','week_map','overlap'].includes(name));
      const presets = [...new Set(['always_on','morning_evening','office_hours','night_owl','custom',...names])].slice(0, 10);
      return `
        <section class="smartCard">
          <div class="row"><h3>时间线调度</h3><span class="status">当前：${escapeHtml(current)}</span></div>
          <div class="presetGrid">${presets.map((name) => `<button class="presetCard ${name === current ? 'active' : ''}" onclick="setSchedulePreset('${name}')"><b>${escapeHtml(name)}</b><small>${name === 'custom' ? '自定义时间段' : '预设模板'}</small></button>`).join('')}</div>
          <div class="smartCard">
            <div class="row"><h3>新建自定义时段</h3><span class="help" data-tip="先定义一个时间段，再选择它挂到哪些日计划。只有进入 day_plans 并被 week_map 使用的时段，保存后才会真正触发。">?</span></div>
            <div class="split">
              <label><span class="fieldLabel">基础信息 <span class="help" data-tip="key 用英文小写、数字、下划线，不能重复；名称展示给人看，例如 午间推送。">?</span></span><input id="tlKey" class="field" placeholder="key，例如 noon_push"></label>
              <label><span class="fieldLabel">显示名称</span><input id="tlName" class="field" placeholder="名称，例如 午间推送"></label>
              <label><span class="fieldLabel">时间窗口 <span class="help" data-tip="填写 24 小时制 HH:MM。结束早于开始表示跨日，例如 23:00 到 06:00。">?</span></span><input id="tlStart" class="field" placeholder="开始，例如 12:00"></label>
              <label><span class="fieldLabel">结束时间</span><input id="tlEnd" class="field" placeholder="结束，例如 13:00"></label>
              <label><span class="fieldLabel">报告模式 <span class="help" data-tip="current 推当前榜单，incremental 只推新增，daily 做全天汇总。">?</span></span><select id="tlReportMode" class="field"><option value="current">当前榜单 current</option><option value="incremental">只推新增 incremental</option><option value="daily">全天汇总 daily</option></select></label>
              <label><span class="fieldLabel">AI 模式</span><select id="tlAiMode" class="field"><option value="current">当前榜单 current</option><option value="daily">全天汇总 daily</option><option value="incremental">增量 incremental</option><option value="follow_report">跟随报告 follow_report</option></select></label>
            </div>
            <div>
              <span class="fieldLabel">生效日计划 <span class="help" data-tip="选择这个时段要加入哪些 day_plans。week_map 会决定这些日计划对应周几。">?</span></span>
              <div class="tagChecks">${renderDayPlanChecks()}</div>
            </div>
            <div>
              <span class="fieldLabel">执行动作 <span class="help" data-tip="采集=抓热榜/RSS，AI分析=生成分析，推送=发送到通知渠道；只推一次可避免同一窗口重复打扰。">?</span></span>
              <div class="tagChecks"><label><input id="tlAnalyze" type="checkbox" checked> AI分析</label><label><input id="tlPush" type="checkbox" checked> 推送</label><label><input id="tlCollect" type="checkbox" checked> 采集</label><label><input id="tlOncePush" type="checkbox" checked> 只推一次</label><label><input id="tlOnceAnalyze" type="checkbox" checked> 只分析一次</label></div>
            </div>
            <button class="ghost" onclick="appendTimelinePeriod()">添加到 custom.periods</button>
          </div>
          ${renderWeekBars()}
        </section>`;
    }

    function renderConfigModules() {
      const active = configModules.find((item) => item.index === state.configModule) || configModules[0];
      return `
        <section class="smartCard">
          <div class="row"><h3>配置模块</h3><span class="status">旧版 1-11 模块入口，点击后下方动态显示可配置内容</span></div>
          <div class="presetButtons">
            ${configModules.map((item) => `<button class="${item.index === active.index ? 'active' : ''}" onclick="selectConfigModule(${item.index})">${item.index}. ${item.title}</button>`).join('')}
          </div>
          ${renderConfigModulePanel(active)}
        </section>`;
    }

    function renderConfigModulePanel(module) {
      const rows = module.fields.map(([label, key, type]) => renderConfigField(module, label, key, type)).join('');
      const preview = renderConfigModulePreview(module);
      return `
        <div class="modulePanel">
          <div class="row"><h3>${module.index}. ${escapeHtml(module.title)}</h3><span class="status">${escapeHtml(module.note)}</span></div>
          <div class="moduleFields">${rows}</div>
          <div class="row">
            <button class="ghost" onclick="jumpConfigModule(${module.index})">定位源码</button>
            <button class="primary" onclick="applyToRuntime()">APPLY 应用同步</button>
            <button class="green" onclick="saveActive()">保存配置</button>
            <button class="orange" onclick="saveAndRun()">SAVE & RUN</button>
          </div>
          <div>
            <h3>当前模块内容</h3>
            <div class="modulePreview">${preview || '<span class="status">未识别到当前模块内容，请检查 config.yaml 的章节标题。</span>'}</div>
          </div>
        </div>`;
    }

    function renderConfigField(module, label, key, type) {
      const value = readConfigScalar(module, key);
      if (type === 'bool') {
        return `<label>${escapeHtml(label)}<select class="field" onchange="updateConfigScalar(${module.index}, '${key}', this.value, '${type}')"><option value="true" ${value === 'true' ? 'selected' : ''}>true</option><option value="false" ${value === 'false' ? 'selected' : ''}>false</option></select></label>`;
      }
      return `<label>${escapeHtml(label)}<input class="field" type="${type === 'number' ? 'number' : 'text'}" value="${escapeAttr(value)}" onchange="updateConfigScalar(${module.index}, '${key}', this.value, '${type}')"></label>`;
    }

    function renderConfigModulePreview(module) {
      const lines = getConfigModuleSection(module).split(/\r?\n/)
        .map((line) => line.trim())
        .filter((line) => line && !line.startsWith('#'))
        .slice(0, 80);
      return lines.map((line, index) => `<div class="moduleLine"><span>${index + 1}</span><span>${escapeHtml(line)}</span></div>`).join('');
    }

    function updateActiveContent() {
      state.contents[state.active] = $('fileEditor').value;
      state.dirty = true;
      renderSmartPanel();
    }

    function parseFrequency(text) {
      const filters = [];
      const groups = [];
      let section = '';
      let current = null;
      for (const raw of text.split(/\r?\n/)) {
        const line = raw.trim();
        const header = line.match(/^\[([^\]]+)\]$/);
        if (header) {
          section = header[1];
          if (!['GLOBAL_FILTER','WORD_GROUPS'].includes(section)) {
            current = {name: section, keywords: [], tags: []};
            groups.push(current);
          }
          continue;
        }
        if (!line || line.startsWith('#')) continue;
        if (section === 'GLOBAL_FILTER') filters.push(line);
        if (current && line.startsWith('@tags:')) current.tags = line.slice(6).split(/[，,\s]+/).filter(Boolean);
        else if (current && !line.startsWith('!')) current.keywords.push(line);
      }
      return {filters, groups};
    }

    function setEditorContent(key, content) {
      state.contents[key] = content;
      if (state.active === key) $('fileEditor').value = content;
      state.dirty = true;
      renderSmartPanel();
      renderRuntimePanels();
    }

    function addGlobalFilter(value, input) {
      ensureUnlocked();
      const word = String(value || '').trim();
      if (!word) return;
      const content = state.contents.frequency || '';
      const next = content.replace('[GLOBAL_FILTER]', `[GLOBAL_FILTER]\n${word}`);
      setEditorContent('frequency', next === content ? `${content}\n[GLOBAL_FILTER]\n${word}\n` : next);
      if (input) input.value = '';
    }

    function removeGlobalFilter(value) {
      ensureUnlocked();
      const lines = (state.contents.frequency || '').split(/\r?\n/).filter((line) => line.trim() !== value);
      setEditorContent('frequency', lines.join('\n'));
    }

    function addFrequencyGroup() {
      ensureUnlocked();
      const name = prompt('关键词组名称');
      if (!name) return;
      const tag = prompt('分类标签，例如 食品饮料 / 美妆护肤 / 风险舆情', '其他') || '其他';
      const block = `\n[${name.trim()}]\n/关键词1|关键词2/\n@tags:${tag.trim()}\n`;
      setEditorContent('frequency', `${state.contents.frequency || ''}\n${block}`);
    }

    function deleteFrequencyGroup(name) {
      ensureUnlocked();
      const lines = (state.contents.frequency || '').split(/\r?\n/);
      const out = [];
      let dropping = false;
      for (const line of lines) {
        const header = line.trim().match(/^\[([^\]]+)\]$/);
        if (header) dropping = header[1] === name;
        if (!dropping) out.push(line);
      }
      setEditorContent('frequency', out.join('\n'));
    }

    function addKeyword(groupName, value, input) {
      ensureUnlocked();
      const word = String(value || '').trim();
      if (!word) return;
      const lines = (state.contents.frequency || '').split(/\r?\n/);
      const out = [];
      let inGroup = false;
      let added = false;
      for (const line of lines) {
        const header = line.trim().match(/^\[([^\]]+)\]$/);
        if (header && inGroup && !added) { out.push(word); added = true; }
        if (header) inGroup = header[1] === groupName;
        if (inGroup && line.trim().startsWith('@tags:') && !added) { out.push(word); added = true; }
        out.push(line);
      }
      if (inGroup && !added) out.push(word);
      setEditorContent('frequency', out.join('\n'));
      if (input) input.value = '';
    }

    function removeKeyword(groupName, keyword) {
      ensureUnlocked();
      let inGroup = false;
      const lines = (state.contents.frequency || '').split(/\r?\n/).filter((line) => {
        const header = line.trim().match(/^\[([^\]]+)\]$/);
        if (header) inGroup = header[1] === groupName;
        return !(inGroup && line.trim() === keyword);
      });
      setEditorContent('frequency', lines.join('\n'));
    }

    function toggleFrequencyTag(groupName, tag, checked) {
      ensureUnlocked();
      const lines = (state.contents.frequency || '').split(/\r?\n/);
      const out = [];
      let inGroup = false, wrote = false;
      for (const line of lines) {
        const header = line.trim().match(/^\[([^\]]+)\]$/);
        if (header && inGroup && !wrote) { out.push(`@tags:${tag}`); wrote = true; }
        if (header) { inGroup = header[1] === groupName; wrote = false; }
        if (inGroup && line.trim().startsWith('@tags:')) {
          const tags = line.trim().slice(6).split(/[，,\s]+/).filter(Boolean);
          const next = checked ? [...new Set([...tags, tag])] : tags.filter((item) => item !== tag);
          out.push(`@tags:${next.join(',')}`);
          wrote = true;
        } else {
          out.push(line);
        }
      }
      setEditorContent('frequency', out.join('\n'));
    }

    function normalizeFrequency() {
      ensureUnlocked();
      setEditorContent('frequency', (state.contents.frequency || '').replace(/\n{3,}/g, '\n\n').trim() + '\n');
    }

    function setSchedulePreset(name) {
      ensureUnlocked();
      setEditorContent('config', setConfigPresetInText(state.contents.config || '', name));
      setStatus(`已选择调度预设：${name}，保存后生效`);
    }

    function appendTimelinePeriod() {
      ensureUnlocked();
      const key = $('tlKey').value.trim();
      const name = $('tlName').value.trim() || key;
      const start = $('tlStart').value.trim();
      const end = $('tlEnd').value.trim();
      const plans = [...document.querySelectorAll('input[name="tlPlan"]:checked')].map((input) => input.value);
      if (!key || !start || !end) throw new Error('请填写 key、开始和结束时间');
      if (!/^[a-zA-Z0-9_-]+$/.test(key)) throw new Error('key 只能使用英文、数字、下划线或中划线');
      if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(start) || !/^([01]\d|2[0-3]):[0-5]\d$/.test(end)) throw new Error('时间请使用 HH:MM，例如 12:30');
      if (!plans.length) throw new Error('请选择至少一个生效日计划');
      const block = `\n    ${key}:\n      name: "${name}"\n      start: "${start}"\n      end: "${end}"\n      collect: ${$('tlCollect').checked}\n      analyze: ${$('tlAnalyze').checked}\n      push: ${$('tlPush').checked}\n      ai_mode: "${$('tlAiMode').value}"\n      report_mode: "${$('tlReportMode').value}"\n      once:\n        analyze: ${$('tlOnceAnalyze').checked}\n        push: ${$('tlOncePush').checked}\n`;
      let content = state.contents.timeline || '';
      const marker = /custom:\n[\s\S]*?periods:\n/;
      content = marker.test(content) ? content.replace(marker, (match) => match + block) : `${content}\ncustom:\n  periods:\n${block}`;
      content = addPeriodToCustomDayPlans(content, key, plans);
      state.contents.config = setConfigPresetInText(state.contents.config || '', 'custom');
      setEditorContent('timeline', content);
      setStatus(`自定义时段已添加并挂到 ${plans.join('、')}，保存后生效`);
    }

    function setConfigPresetInText(content, name) {
      return content.match(/preset:\s*["']?[^"'\n#]+/)
        ? content.replace(/preset:\s*["']?[^"'\n#]+/, `preset: "${name}"`)
        : `${content}\nschedule:\n  enabled: true\n  preset: "${name}"\n`;
    }

    function renderWeekBars() {
      const days = ['周一','周二','周三','周四','周五','周六','周日'];
      const schedule = parseTimelineSchedule();
      const html = days.map((day, index) => {
        const plan = schedule.weekMap[String(index + 1)] || 'all_day';
        const blocks = (schedule.dayPlans[plan] || []).map((key) => renderTimelineBarBlock(schedule.periods[key])).join('');
        return `<div class="barRow"><span>${day}</span><div class="barTrack">${blocks || '<span class="barBlock" style="left:0%;width:100%;background:#94a3b8">默认规则</span>'}</div></div>`;
      }).join('');
      return `<div class="smartCard"><h3>周视图</h3><div class="barWeek">${html}</div></div>`;
    }

    function addPeriodToCustomDayPlans(content, key, planNames) {
      const selected = new Set(planNames);
      const lines = content.split(/\r?\n/);
      let inCustom = false;
      let inDayPlans = false;
      let currentPlan = '';
      for (let index = 0; index < lines.length; index += 1) {
        const line = lines[index];
        const trimmed = line.trim();
        const indent = indentOf(line);
        if (indent === 0 && trimmed === 'custom:') inCustom = true;
        else if (inCustom && indent === 0 && trimmed && !trimmed.startsWith('#')) inCustom = false;
        if (!inCustom) continue;
        if (indent === 2 && trimmed === 'day_plans:') {
          inDayPlans = true;
          continue;
        }
        if (inDayPlans && indent <= 2 && trimmed && !trimmed.startsWith('#') && trimmed !== 'day_plans:') {
          inDayPlans = false;
          currentPlan = '';
        }
        if (!inDayPlans) continue;
        const plan = trimmed.match(/^([A-Za-z0-9_-]+):\s*$/);
        if (indent === 4 && plan) {
          currentPlan = plan[1];
          continue;
        }
        if (currentPlan && selected.has(currentPlan) && indent === 6 && trimmed.startsWith('periods:')) {
          const existing = (trimmed.match(/\[(.*)\]/) || [,''])[1].split(',').map((item) => yamlLineValue(item)).filter(Boolean);
          const next = [...new Set([...existing, key])];
          lines[index] = `      periods: [${next.map((item) => JSON.stringify(item)).join(', ')}]`;
          selected.delete(currentPlan);
        }
      }
      return lines.join('\n');
    }

    function timeToMinutes(value) {
      const match = String(value || '').match(/^(\d{2}):(\d{2})$/);
      return match ? Number(match[1]) * 60 + Number(match[2]) : 0;
    }

    function renderTimelineBarBlock(period) {
      if (!period?.start || !period?.end) return '';
      const start = timeToMinutes(period.start);
      let end = timeToMinutes(period.end);
      if (end <= start) end = 1440;
      const left = Math.max(0, Math.min(100, start / 1440 * 100));
      const width = Math.max(2, Math.min(100 - left, (end - start) / 1440 * 100));
      const color = period.push === 'false' ? '#94a3b8' : period.report_mode === 'daily' ? '#5765e8' : '#4f7cff';
      return `<span class="barBlock" style="left:${left}%;width:${width}%;background:${color}">${escapeHtml(period.name || period.key)}</span>`;
    }

    function selectConfigModule(index) {
      state.configModule = index;
      renderSmartPanel();
      jumpConfigModule(index);
    }

    function getConfigModuleBounds(module) {
      const text = state.contents.config || '';
      const startPattern = new RegExp(`^#\\s*${escapeRegExp(module.section)}(?:\\s|$)`, 'm');
      const startMatch = startPattern.exec(text);
      if (!startMatch) return {start: -1, end: -1};
      const headingPattern = /^#\s*(?:1\.5|[1-9]\.|10\.|11\.)(?:\s|$)/gm;
      headingPattern.lastIndex = startMatch.index + 1;
      const nextMatch = headingPattern.exec(text);
      return {start: startMatch.index, end: nextMatch ? nextMatch.index : text.length};
    }

    function getConfigModuleSection(module) {
      const bounds = getConfigModuleBounds(module);
      if (bounds.start < 0) return '';
      return (state.contents.config || '').slice(bounds.start, bounds.end);
    }

    function readConfigScalar(module, key) {
      const match = new RegExp(`(^\\s*${escapeRegExp(key)}\\s*:\\s*)([^#\\n]*)`, 'm').exec(getConfigModuleSection(module));
      return match ? String(match[2]).trim().replace(/^["']|["']$/g, '') : '';
    }

    function updateConfigScalar(moduleIndex, key, value, type) {
      ensureUnlocked();
      const module = configModules.find((item) => item.index === moduleIndex);
      if (!module) return;
      const text = state.contents.config || '';
      const bounds = getConfigModuleBounds(module);
      if (bounds.start < 0) return;
      const section = text.slice(bounds.start, bounds.end);
      const formatted = formatConfigValue(value, type);
      const fieldPattern = new RegExp(`(^\\s*${escapeRegExp(key)}\\s*:\\s*)([^#\\n]*)(.*$)`, 'm');
      const nextSection = fieldPattern.test(section)
        ? section.replace(fieldPattern, `$1${formatted}$3`)
        : `${section.trimEnd()}\n  ${key}: ${formatted}\n`;
      setEditorContent('config', text.slice(0, bounds.start) + nextSection + text.slice(bounds.end));
      state.configModule = moduleIndex;
    }

    function formatConfigValue(value, type) {
      const raw = String(value ?? '').trim();
      if (type === 'bool') return raw === 'true' ? 'true' : 'false';
      if (type === 'number') return raw || '0';
      if (raw === '' || /[:#\[\]{}]/.test(raw)) return JSON.stringify(raw);
      return JSON.stringify(raw);
    }

    function jumpConfigModule(index) {
      const module = configModules.find((item) => item.index === index);
      const marker = module?.section;
      const editor = $('fileEditor');
      const match = marker ? new RegExp(`^#\\s*${escapeRegExp(marker)}(?:\\s|$)`, 'm').exec(editor.value) : null;
      const pos = match ? match.index : -1;
      if (pos >= 0) {
        editor.focus();
        editor.setSelectionRange(pos, pos);
      }
    }

    async function loadActive() {
      const loaded = await requestJson('/api/load?file=' + encodeURIComponent(state.active));
      state.contents[state.active] = loaded.content || '';
      const file = activeFileMeta();
      if (file) file.updated_at = loaded.updated_at || '';
      renderAll();
      setStatus('当前文件已重新读取');
    }

    async function loadDefaultFile() {
      ensureUnlocked();
      const loaded = await requestJson('/api/load?default=true&file=' + encodeURIComponent(state.active));
      state.contents[state.active] = loaded.content || '';
      renderAll();
      setStatus('默认配置已加载到当前编辑区，保存后生效');
    }

    async function saveActive() {
      ensureUnlocked();
      updateActiveContent();
      const result = await requestJson('/api/save', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({file: state.active, content: state.contents[state.active] || ''})
      });
      const file = activeFileMeta();
      if (file) file.updated_at = result.updated_at || '';
      state.dirty = false;
      await refreshRuntimeOnly();
      renderAll();
      setStatus('当前配置已保存', 'good');
    }

    async function saveAllFiles() {
      ensureUnlocked();
      updateActiveContent();
      for (const file of state.files) {
        await requestJson('/api/save', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({file: file.key, content: state.contents[file.key] || ''})
        });
      }
      state.dirty = false;
      await loadAll();
    }

    async function applyToRuntime() {
      setTaskState({title: '应用同步', phase: '正在保存配置', detail: '正在写入配置文件并重载后端运行态。'});
      try {
        await saveAllFiles();
        setTaskState({title: '应用同步', phase: '已完成', detail: `已将 ${state.files.length} 个配置文件保存并同步到后端运行态。`, tone: 'success'});
        setStatus('所有配置已保存并同步到后端运行态', 'good');
      } catch (error) {
        setTaskState({title: '应用同步', phase: '失败', detail: error.message || '应用同步失败，请检查配置格式与后端日志。', tone: 'error'});
        throw error;
      }
    }

    async function saveAndRun() {
      setTaskState({title: '采集同步', phase: '正在保存配置', detail: '正在保存配置文件，随后启动全部启用数据源的采集。'});
      try {
        await saveAllFiles();
        setTaskState({title: '采集同步', phase: '正在采集', detail: '正在依次采集全部启用数据源；外部源响应时间会影响完成时间。'});
        setStatus('配置已保存，开始同步采集...');
        const result = await requestJson('/api/refresh', {method: 'POST'});
        await loadAll();
        const failures = (result.failures || []).map((item) => `${item.source_id} [${item.error_category || 'collection_error'}]：${item.error}`);
        setTaskState({
          title: '采集同步',
          phase: failures.length ? '部分完成' : '已完成',
          detail: `已保存或更新 ${result.saved || 0} 条内容；失败 ${failures.length} 个数据源。`,
          tone: failures.length ? 'error' : 'success',
          failures
        });
        setStatus(`同步完成：保存 ${result.saved || 0} 条，失败 ${failures.length} 个源`, failures.length ? 'bad' : 'good');
      } catch (error) {
        setTaskState({title: '采集同步', phase: '失败', detail: error.message || '采集任务未能完成，请检查后端日志。', tone: 'error'});
        throw error;
      }
    }

    function openSaveProfileDialog() {
      ensureUnlocked();
      $('saveProfileName').value = '';
      $('saveProfileDialog').classList.remove('hidden');
      $('saveProfileName').focus();
    }

    function closeSaveProfileDialog() {
      $('saveProfileDialog').classList.add('hidden');
    }

    function openLoadProfileDialog() {
      ensureUnlocked();
      const picker = $('profilePicker');
      picker.innerHTML = state.profiles.length
        ? state.profiles.map((profile) => `<button type="button" onclick="selectProfile('${escapeAttr(profile.name)}')"><b>${escapeHtml(profile.name)}</b><small>${escapeHtml(profile.updated_at || '')}</small></button>`).join('')
        : '<span class="status">暂无已保存方案。</span>';
      $('loadProfileDialog').classList.remove('hidden');
    }

    function closeLoadProfileDialog() {
      $('loadProfileDialog').classList.add('hidden');
    }

    async function selectProfile(name) {
      await loadProfile(name);
      closeLoadProfileDialog();
      setTaskState({title: '读取方案', phase: '已载入', detail: `方案“${name}”已自动匹配到编辑区，点击 APPLY 应用同步后生效。`, tone: 'success'});
    }

    async function saveProfile() {
      ensureUnlocked();
      const name = $('saveProfileName').value.trim();
      if (!name) {
        $('saveProfileName').focus();
        setStatus('请输入方案名称', 'bad');
        return;
      }
      updateActiveContent();
      await requestJson('/api/profiles/save', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name, files: state.contents})
      });
      const profiles = await requestJson('/api/profiles/list');
      state.profiles = profiles.profiles || [];
      renderProfiles();
      closeSaveProfileDialog();
      setStatus('方案已保存', 'good');
    }

    async function loadProfile(name) {
      ensureUnlocked();
      const loaded = await requestJson('/api/profiles/load?name=' + encodeURIComponent(name));
      if (loaded.files) {
        Object.assign(state.contents, loaded.files);
      } else if (loaded.content) {
        state.contents[state.active] = loaded.content;
      }
      renderAll();
      setStatus(`方案“${name}”已加载到编辑区，点击 APPLY 应用同步后生效。`, 'good');
    }

    function copyActive() {
      navigator.clipboard?.writeText(state.contents[state.active] || '');
      setStatus('当前配置已复制');
    }

    function cloudDatabasePayload() {
      return {
        provider: $('databaseProvider').value, connection_url: $('databaseUrl').value.trim(),
        host: $('databaseHost').value.trim(), port: $('databasePort').value.trim(),
        database: $('databaseName').value.trim(), username: $('databaseUsername').value.trim(),
        password: $('databasePassword').value, sslmode: $('databaseSslmode').value,
        pool_size: $('databasePoolSize').value.trim()
      };
    }

    async function checkCloudDatabase() {
      ensureUnlocked();
      state.databaseConnection = {status: 'checking'};
      if (state.active === 'frequency') renderSmartPanel();
      const statusNode = $('databaseStatus');
      if (statusNode) { statusNode.textContent = '正在验证 PostgreSQL 连接...'; statusNode.className = 'status'; }
      try {
        const result = await requestJson('/api/check-cloud-database', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(cloudDatabasePayload())});
        state.databaseConnection = {status: result.success ? 'valid' : 'invalid', message: result.message || ''};
        if (state.active === 'frequency') renderSmartPanel();
        const refreshedStatus = $('databaseStatus');
        refreshedStatus.textContent = result.success ? `连接成功：${result.database}，${result.server}，${result.latency_ms}ms` : `连接失败：${result.message || '未知错误'}`;
        refreshedStatus.className = 'status ' + (result.success ? 'good' : 'bad');
      } catch (error) {
        state.databaseConnection = {status: 'invalid', message: error.message || ''};
        if (state.active === 'frequency') renderSmartPanel();
        $('databaseStatus').textContent = `连接失败：${error.message}`;
        $('databaseStatus').className = 'status bad';
      }
    }

    async function saveCloudDatabase() {
      ensureUnlocked();
      const result = await requestJson('/api/cloud-database-settings', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(cloudDatabasePayload())});
      state.runtime.cloud_database = result.settings || {};
      state.databaseConnection = {status: 'pending'};
      renderSmartPanel();
      $('databaseStatus').textContent = '云端 PostgreSQL 连接档案已保存；当前 SQLite 运行逻辑未改变。';
      $('databaseStatus').className = 'status good';
    }

    async function backupDatabase() {
      ensureUnlocked();
      const result = await requestJson('/api/database-backup', {method: 'POST'});
      const includes = result.includes || {};
      const cloud = includes.cloud_runtime_logs ? `，云端运行日志 ${includes.cloud_runtime_logs} 条` : '';
      const warning = result.warning ? ` 云端日志导出提示：${result.warning}` : '';
      $('databaseStatus').textContent = `备份成功：${result.filename}。路径：${result.path}。已包含 SQLite 数据库、配置文件${cloud}。${warning}`;
      $('databaseStatus').className = 'status good';
    }

    function renderModelOptions(provider, selectedModel) {
      const models = [...new Set([selectedModel, ...(provider?.models || [])].filter(Boolean))];
      $('aiModel').innerHTML = models.map((model) => `<option value="${escapeAttr(model)}">${escapeHtml(model)}</option>`).join('');
      if (selectedModel) $('aiModel').value = selectedModel;
    }

    function selectProvider() {
      ensureUnlocked();
      const provider = state.aiProviders.find((item) => item.name === $('aiProvider').value);
      if (!provider) return;
      $('aiBase').value = provider.api_base || '';
      renderModelOptions(provider, provider.models?.[0] || '');
      setStatus(`已选择 Provider：${provider.name}`);
    }

    function toggleCustomProvider() {
      ensureUnlocked();
      $('customProvider').classList.toggle('hidden');
    }

    async function saveCustomProvider() {
      ensureUnlocked();
      const name = $('customProviderName').value.trim();
      const apiBase = $('customProviderBase').value.trim();
      const models = $('customProviderModels').value.split(/[，,]/).map((item) => item.trim()).filter(Boolean);
      if (!name || !apiBase || !models.length) throw new Error('请填写自定义名称、API Base 和至少一个模型');
      if (state.aiProviders.some((item) => item.name === name && item.api_base !== apiBase)) throw new Error('自定义名称不能重复');
      const response = await requestJson('/api/ai-providers', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name, api_base: apiBase, models})
      });
      state.aiProviders = response.providers || [];
      $('customProvider').classList.add('hidden');
      renderRuntimePanels();
      $('aiProvider').value = name;
      selectProvider();
      setStatus('自定义 Provider 已保存', 'good');
    }

    async function saveAISettings() {
      ensureUnlocked();
      const result = await requestJson('/api/ai-settings', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          api_base: $('aiBase').value,
          model: $('aiModel').value,
          api_key: $('aiKey').value,
          timeout: $('aiTimeout').value,
          role: $('aiRole').value,
          provider: $('aiProvider').value,
          soul: $('aiSoul').value
        })
      });
      state.runtime = result.runtime;
      await loadActive();
      renderRuntimePanels();
      setStatus('大模型配置已保存，API KEY 已写入 config/.env', 'good');
    }

    async function checkAI() {
      const result = await requestJson('/api/check_ai_connection', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({api_base: $('aiBase').value, model: $('aiModel').value, api_key: $('aiKey').value, role: $('aiRole').value})
      });
      setLatency(result.latency_ms);
      $('aiStatus').textContent = result.message;
      $('aiStatus').className = 'status ' + (result.success ? 'good' : 'bad');
    }

    async function loadModels() {
      const result = await requestJson('/api/get_ai_models', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({api_base: $('aiBase').value, model: $('aiModel').value, api_key: $('aiKey').value})
      });
      const provider = state.aiProviders.find((item) => item.name === $('aiProvider').value);
      const models = result.models || [];
      const selected = models.includes($('aiModel').value) ? $('aiModel').value : (result.selected || models[0] || '');
      renderModelOptions(provider ? {...provider, models} : {models}, selected);
      setLatency(result.latency_ms);
      $('aiStatus').innerHTML = result.success ? '已读取与当前 API Base 和 API Key 匹配的模型列表。' : (result.message || '读取模型失败，已显示本地已配置模型。');
      $('aiStatus').className = 'status ' + (result.success ? 'good' : 'bad');
    }

    function setLatency(ms) {
      const badge = $('latencyBadge');
      if (!badge) return;
      if (ms === null || ms === undefined || Number.isNaN(Number(ms))) {
        badge.classList.add('hidden');
        badge.textContent = '';
        return;
      }
      const value = Number(ms);
      badge.classList.remove('hidden');
      badge.textContent = `延迟 ${value} ms`;
      badge.style.background = latencyColor(value);
    }

    function latencyColor(ms) {
      if (ms < 100) return '#065f46';
      if (ms < 200) return '#047857';
      if (ms < 300) return '#65a30d';
      if (ms <= 350) return '#f59e0b';
      if (ms <= 450) return '#dc2626';
      return '#991b1b';
    }

    function toggleLock() {
      state.locked = !state.locked;
      applyLockState();
      renderTabs();
    }

    function applyLockState() {
      $('fileEditor').disabled = state.locked;
      document.querySelectorAll('.field').forEach((field) => { field.disabled = state.locked; });
      $('lockBtn').textContent = state.locked ? '解锁编辑' : '锁定编辑';
      $('lockBtn').className = state.locked ? 'locked' : 'danger';
      $('lockStatus').textContent = state.locked ? '默认锁死，点击解锁后才能修改/保存' : '已解锁，可修改配置';
    }

    async function refreshRuntimeOnly() {
      const [runtime, overview, summary] = await Promise.all([
        requestJson('/settings/runtime'),
        requestJson('/overview'),
        requestJson('/api/report/latest_summary')
      ]);
      state.runtime = runtime;
      state.overview = overview;
      state.latest = summary.latest || [];
    }

    function ensureUnlocked() {
      if (state.locked) throw new Error('当前处于锁定编辑状态，请先点击“解锁编辑”。');
    }

    function activeFileMeta() {
      return state.files.find((file) => file.key === state.active);
    }

    function setStatus(message, tone) {
      $('status').textContent = message || '';
      $('status').className = 'status ' + (tone || '');
    }

    function escapeHtml(value) {
      return String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
    }

    function escapeAttr(value) {
      return escapeHtml(value).replace(/"/g, '&quot;');
    }

    function escapeRegExp(value) {
      return String(value ?? '').replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    }

    window.addEventListener('error', (event) => setStatus(event.message, 'bad'));
    window.addEventListener('unhandledrejection', (event) => setStatus(event.reason?.message || String(event.reason), 'bad'));

    // 完整日志查看器功能
    let fullLogRefreshInterval = null;

    async function openFullLogViewer() {
      $('fullLogDialog').classList.remove('hidden');
      await loadAvailableLogDates();
      await loadFullLogs('current');
      startFullLogAutoRefresh();
    }

    function closeFullLogViewer() {
      $('fullLogDialog').classList.add('hidden');
      stopFullLogAutoRefresh();
    }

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

    async function loadFullLogs(date = 'current') {
      const logContent = $('fullLogContent');
      const logInfo = $('fullLogInfo');
      const logUpdateTime = $('fullLogUpdateTime');

      logContent.textContent = '加载中...';

      try {
        const result = await requestJson(`/api/logs/read?date=${encodeURIComponent(date)}`);

        if (result.success) {
          const logs = result.content || '# 暂无日志内容';
          logContent.innerHTML = highlightLogText(logs);

          const lines = logs.split('\\n').length;
          const sizeKB = (new Blob([logs]).size / 1024).toFixed(2);
          logInfo.textContent = `日志行数: ${lines} | 大小: ${sizeKB} KB`;

          const updateTime = new Date(result.timestamp || Date.now()).toLocaleString('zh-CN');
          logUpdateTime.textContent = `最后更新: ${updateTime}`;

          if ($('autoScrollCheckbox').checked) {
            logContent.scrollTop = logContent.scrollHeight;
          }
        } else {
          logContent.textContent = `# 加载失败: ${result.error || '未知错误'}`;
        }
      } catch (error) {
        console.error('加载日志失败:', error);
        logContent.textContent = `# 加载失败: ${error.message}`;
      }
    }

    function highlightLogText(text) {
      return text.split('\n').map(line => {
        // 提取时间戳和日志级别
        const timeMatch = line.match(/^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})/);
        const levelMatch = line.match(/\[(ERROR|CRITICAL|WARN|WARNING|INFO|DEBUG|SUCCESS)\]/i);

        if (!timeMatch || !levelMatch) {
          // 非标准格式，使用原有逻辑
          if (/ERROR|CRITICAL|Exception|Failed|失败|错误|Traceback/i.test(line)) {
            return `<span style="color:#ef4444">${escapeHtml(line)}</span>`;
          } else if (/WARNING|WARN|注意|警告/i.test(line)) {
            return `<span style="color:#f59e0b">${escapeHtml(line)}</span>`;
          } else {
            return `<span style="color:#10b981">${escapeHtml(line)}</span>`;
          }
        }

        const level = levelMatch[1].toUpperCase();
        const isError = ['ERROR', 'CRITICAL'].includes(level);
        const isWarning = ['WARN', 'WARNING'].includes(level);
        const color = isError ? '#ef4444' : isWarning ? '#f59e0b' : '#10b981';

        return `<span style="color:${color}">${escapeHtml(line)}</span>`;
      }).join('\n');
    }

    function switchFullLogDate(date) {
      loadFullLogs(date);
      if (date !== 'current') {
        stopFullLogAutoRefresh();
      } else {
        startFullLogAutoRefresh();
      }
    }

    function refreshFullLogs() {
      const date = $('logDateSelector').value;
      loadFullLogs(date);
    }

    async function downloadFullLogs() {
      const date = $('logDateSelector').value;
      try {
        const response = await fetch(`/api/logs/download?date=${encodeURIComponent(date)}`);
        if (response.ok) {
          const blob = await response.blob();
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          const filename = date === 'current'
            ? `runtime_current_${new Date().toISOString().split('T')[0]}.log`
            : `runtime_${date}.log`;
          a.download = filename;
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          window.URL.revokeObjectURL(url);
        } else {
          alert('日志下载失败');
        }
      } catch (error) {
        console.error('下载日志失败:', error);
        alert('日志下载失败: ' + error.message);
      }
    }

    function startFullLogAutoRefresh() {
      stopFullLogAutoRefresh();
      const date = $('logDateSelector').value;
      if (date === 'current') {
        fullLogRefreshInterval = setInterval(() => {
          loadFullLogs('current');
        }, 180000); // 3分钟
      }
    }

    function stopFullLogAutoRefresh() {
      if (fullLogRefreshInterval) {
        clearInterval(fullLogRefreshInterval);
        fullLogRefreshInterval = null;
      }
    }

    // 日志搜索功能
    let originalLogContent = '';
    let currentSearchKeyword = '';

    function searchLogs() {
      const keyword = $('logSearchInput').value.trim();
      if (!keyword) {
        alert('请输入搜索关键词');
        return;
      }

      currentSearchKeyword = keyword;
      const logContent = $('fullLogContent');

      // 保存原始内容
      if (!originalLogContent) {
        originalLogContent = logContent.textContent;
      }

      const lines = originalLogContent.split('\n');
      const matchedLines = [];
      let matchCount = 0;

      lines.forEach((line, index) => {
        if (line.toLowerCase().includes(keyword.toLowerCase())) {
          matchCount++;
          // 高亮匹配的关键词
          const highlightedLine = line.replace(
            new RegExp(escapeRegExp(keyword), 'gi'),
            match => `<mark style="background:#fbbf24;color:#000;padding:2px 4px;border-radius:2px">${match}</mark>`
          );
          matchedLines.push({
            lineNum: index + 1,
            content: highlightedLine
          });
        }
      });

      if (matchCount === 0) {
        showSearchStatus(`未找到包含 "${keyword}" 的日志`, 'warn');
        return;
      }

      // 显示搜索结果
      const resultHtml = matchedLines.map(item =>
        `<div style="margin-bottom:4px;border-left:3px solid #1f6bff;padding-left:8px">` +
        `<span style="color:#6b7280;margin-right:8px">[行 ${item.lineNum}]</span>` +
        `${item.content}` +
        `</div>`
      ).join('');

      logContent.innerHTML = resultHtml;
      showSearchStatus(`找到 ${matchCount} 条匹配结果，关键词: "${keyword}"`, 'success');

      // 关闭自动滚动
      $('autoScrollCheckbox').checked = false;
    }

    function clearLogSearch() {
      currentSearchKeyword = '';
      $('logSearchInput').value = '';

      if (originalLogContent) {
        const logContent = $('fullLogContent');
        logContent.innerHTML = highlightLogText(originalLogContent);
        originalLogContent = '';
      }

      hideSearchStatus();
      $('autoScrollCheckbox').checked = true;
    }

    function showSearchStatus(message, type = 'info') {
      const status = $('logSearchStatus');
      status.textContent = message;
      status.style.display = 'block';

      if (type === 'success') {
        status.style.background = 'rgba(16,185,129,0.1)';
        status.style.borderColor = 'rgba(16,185,129,0.3)';
        status.style.color = '#10b981';
      } else if (type === 'warn') {
        status.style.background = 'rgba(245,158,11,0.1)';
        status.style.borderColor = 'rgba(245,158,11,0.3)';
        status.style.color = '#f59e0b';
      } else {
        status.style.background = 'rgba(31,107,255,0.1)';
        status.style.borderColor = 'rgba(31,107,255,0.3)';
        status.style.color = '#1f6bff';
      }
    }

    function hideSearchStatus() {
      $('logSearchStatus').style.display = 'none';
    }

    function stopFullLogAutoRefresh() {
      if (fullLogRefreshInterval) {
        clearInterval(fullLogRefreshInterval);
        fullLogRefreshInterval = null;
      }
    }

    loadAll().catch((error) => setStatus('读取失败：' + error.message, 'bad'));
  </script>
</body>
</html>
"""
