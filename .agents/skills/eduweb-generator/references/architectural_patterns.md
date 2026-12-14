# 互動學習網站架構模式指南 (Architectural Patterns Guide)

本文件匯總 EduWeb Studio Engine 生成純前端學習應用程式時的標準架構模式與元件契約。

---

## 一、 單頁狀態機模式 (SPA State Machine Pattern)

學習網站的畫面生命週期由 `app.js` 中的單一狀態機管理：

```javascript
const AppState = {
  currentUnit: 1,         // 當前選取單元 (1..N)
  currentLevel: 1,        // 當前選取難度 (0..4)
  currentQuestionIndex: 0,// 當前題目索引
  activeMode: 'standard', // 'standard' | 'weakness' | 'cram'
  filterBookmarkOnly: false,
  shuffledOptions: {},    // 緩存當前題目洗牌後的選項順序
  dynamicInstances: {}    // 緩存當前題目動態換數字後的數值實例
};
```

### 狀態轉換事件流程：
1. **切換單元/層級**：
   - 清除目前題目的輸入框狀態。
   - 觸發 `renderQuestionList()` 重新計算掌握度徽章。
   - 觸發 `renderActiveQuestion()` 渲染當前題目。
2. **點擊「🎲 換一組數字」**：
   - 調用 `DYNAMIC_GENERATORS[qid]()`。
   - 更新 `AppState.dynamicInstances[qid]`。
   - 局部重繪 Given Data 卡片、題目文字與公式變數。
   - 自動清空答題輸入框與答案反饋狀態。
3. **點擊「💡 提示公式」**：
   - 展開提示容器，觸發 KaTeX 局部渲染。
   - 自動將該題在 LocalStorage 的掌握度標記為 🟡（需加強）。
4. **提交答案**：
   - 經由 `parseDefensiveNumeric()` 取得使用者數值。
   - 依據公差比對結果，彈出正向或反思 Modal。
   - 立即調用 `StorageManager.recordAnswer()` 持久化狀態。
   - 重新計算頂部進度條與單元精通圓環。

---

## 二、 雙欄響應式佈局契約 (Two-Column Responsive Layout Contract)

```html
<div class="app-layout">
  <!-- 左側邊欄：進度看板與單元導覽 -->
  <aside class="sidebar" id="sidebar">
    <div class="brand-header">...</div>
    <div class="mastery-overview-card">
      <!-- 全域環形進度條 SVG -->
      <svg class="progress-ring">...</svg>
      <div class="stats-text">已精通 18 / 56 題 (32%)</div>
    </div>
    <nav class="unit-nav">
      <button class="unit-btn active" data-unit="1">單元一：相似度與距離</button>
      ...
    </nav>
    <div class="quick-modes">
      <button id="btnWeaknessMode" class="btn-warning">🎯 弱點清剿模式</button>
      <button id="btnCramMode" class="btn-accent">⚡ 考前救急包</button>
    </div>
  </aside>

  <!-- 右側主作答區 -->
  <main class="main-content">
    <header class="level-tabs" id="levelTabs">
      <button class="level-tab active" data-level="0">Level 0 觀念探索</button>
      <button class="level-tab" data-level="1">Level 1 核心選擇</button>
      <button class="level-tab" data-level="2">Level 2 基礎手算</button>
      <button class="level-tab" data-level="3">Level 3 綜合進階</button>
      <button class="level-tab" data-level="4">Level 4 魔王變形</button>
    </header>

    <div class="question-container" id="questionContainer">
      <!-- 動態注入題目卡片 -->
    </div>
  </main>
</div>
```

---

## 三、 計算題 Given Data 卡片標準設計

```html
<div class="given-data-card">
  <div class="given-data-header">
    <span class="badge-tag">📊 Given Data 題目條件</span>
    <button class="btn-shuffle-param" onclick="App.shuffleCurrentQuestion()">🎲 換一組數字</button>
  </div>
  <div class="given-data-grid">
    <div class="data-item">
      <span class="param-name">第一廠區用水比例 \(r_1\)</span>
      <span class="param-val">0.40</span>
    </div>
    <div class="data-item">
      <span class="param-name">第二廠區用水比例 \(r_2\)</span>
      <span class="param-val">0.35</span>
    </div>
    <div class="data-item">
      <span class="param-name">總水資源上限 \(W\)</span>
      <span class="param-val">120,000 噸</span>
    </div>
  </div>
</div>
```

- 樣式要求：
  - 邊框採用 `1.5px solid #e2e8f0`，背景 `#f8fafc`。
  - `param-val` 字型採用等寬字體（`font-family: ui-monospace, monospace`），大小 $\ge 1.1\text{rem}$，字重 `600`。
  - 換一組數字按鈕必須有明顯的點擊漣漪或按下微動態（Active scaling: `transform: scale(0.97)`）。
