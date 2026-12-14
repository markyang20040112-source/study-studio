# 互動學習網站標準 3 層架構規範 (Studio Engine 3-Tier Architecture)

> **核心設計原則**：**零依賴（Zero-Dependency）、零構建（Zero-Build）、離線優先（Offline-First）、高度互動（High-Interactivity）**。  
> 任何經由 EduWeb Studio Engine 生成的學習應用，均無需依賴 Webpack/Vite 等複雜打包工具，學生下載後雙擊即可在任何現代瀏覽器（Chrome, Edge, Safari, Firefox）離線運行。

---

## 總體架構概覽

```
┌────────────────────────────────────────────────────────────────────────┐
│              第 1 層：展示與互動微元件層 (Presentation Layer)          │
│  - 語意化 HTML5 單頁結構 (SPA)                                         │
│  - 雙欄自適應排版 (桌面寬螢幕雙欄 >=1024px, 平板手機單欄流體響應)        │
│  - 48px 觸控熱區、高對比 WCAG AA 色彩規範 (Slate / Indigo / Emerald)   │
│  - Level 0 互動探索微元件 (SVG 向量動態尺規、矩陣聚焦點亮光圈)           │
│  - KaTeX 數學公式動態排版引擎 (CDN 引入 + 防禦渲染保護)                │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ 事件驅動 / 雙向渲染
┌───────────────────────────────────▼────────────────────────────────────┐
│              第 2 層：教學階梯與決策邏輯層 (Pedagogical Logic Layer)     │
│  - 5 級階梯式能力遞進控制器 (Level 0 ~ Level 4)                        │
│  - 防禦型數值輸入解析管道 (全形轉半形、貨幣/單位剝離、千分位正規化)    │
│  - 彈性數值公差與容錯比對引擎 (絕對誤差 $\pm 0.05$ / 相對誤差 $1\%$)    │
│  - 選項隨機洗牌器與干擾項陷阱回饋 (Distractor Feedback)               │
│  - 弱點清剿模式 (Focus Weakness) 與 考前救急包模式 (Quick Cram)        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ 讀寫操作 / 狀態派發
┌───────────────────────────────────▼────────────────────────────────────┐
│              第 3 層：狀態管理與雙層數據層 (State & Data Layer)         │
│  - 雙層數據解耦庫：                                                    │
│    * 靜態種子層 (`RAW_QUESTIONS`)：教材原始經典數值與詳解              │
│    * 純函數隨機層 (`DYNAMIC_GENERATORS`)：蒙地卡羅防死背參數變形器    │
│  - HTML5 LocalStorage 輕量持久化控制器 (`storage.js`)                  │
│  - 三色掌握度追蹤 (⚪ 未作答 / 🟡 需加強 / 🟢 已精通)                  │
│  - JSON 格式學習進度備份匯出與匯入引擎                                │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 第 1 層：展示與互動微元件層 (Presentation Layer)

### 1. 樣式與排版規範
- **CSS 變數系統**：採用現代設計色彩系統（基於 Tailwind Slate 色盤調校）：
  - 主色調（Primary / Brand）：`#4f46e5` (Indigo-600)
  - 成功色（Mastered）：`#10b981` (Emerald-500)
  - 警告/加強色（Review）：`#f59e0b` (Amber-500)
  - 表面層次（Surfaces）：`#ffffff` (Card), `#f8fafc` (Background), `#0f172a` (Text Primary)
- **響應式斷點**：
  - `< 768px`：手機直向視圖，單欄流體滾動，按鈕置底或滿版，最小觸控熱區 $\ge 48\text{px}$。
  - `768px ~ 1023px`：平板橫向視圖，單元選擇側邊欄可折疊。
  - `\ge 1024px`：桌面雙欄布局：左側為進度儀表板與單元導覽，右側為題目作答與互動模擬區。
- **無障礙 (A11y)**：
  - 所有輸入框均具備對應的 `<label>` 或 `aria-label`。
  - 對比度符合 WCAG AA 標準（文字對背景 $\ge 4.5:1$）。

### 2. 核心互動微元件 (Micro-Interactions)
- **Level 0 互動探索器**：針對抽象概念提供所見即所得的操作體驗。
  - *範例 A*：SMC vs Jaccard 雙 0 實驗器：滑動條動態增加未購買項目數 $d$，直觀呈現 SMC 虛高至 $0.99$ 而 Jaccard 穩定不變的數學本質。
  - *範例 B*：百分位數動態尺規：依板書公式 $L_x = \frac{x}{100}(n-1)+1$ 動態在刻度軸上滑動游標，即時標註相鄰資料點與線性內插分量。
  - *範例 C*：決策準則心態視覺化矩陣：切換「樂觀、悲觀、等機率、最小遺憾」四個開關時，矩陣格子即時以光圈聚焦（Spotlight Glow）當前決策的關注點。
- **Given Data 獨立卡片**：
  - 針對計算題型，在題目上方獨立闢出 Given Data 卡片。
  - 採用等寬數字字型（Monospace），加大粗體標記關鍵變數（如 $c_1=30, p=0.45$），減輕學生從落落長題目敘述中抓取數值的認知負擔。
- **虛擬符號晶片盤 (Universal Symbol Palette)**：
  - 提供常用數學符號（$\ge, \le, \neq, \mu, \sigma, \lambda, \infty$）的點擊直輸按鈕，方便平板與手機作答。

---

## 第 2 層：教學階梯與決策邏輯層 (Pedagogical Logic Layer)

### 1. 五級階梯式能力遞進模型 (Pedagogical Ladder)
EduWeb 引擎要求任何生成的學習網站，題庫必須劃分為五大階梯：

| 階梯層級 | 名稱 | 定位與教學目標 | 作答形式 |
| :--- | :--- | :--- | :--- |
| **Level 0** | **觀念探索 (Explore)** | 建立「Why this matters」直覺，透過動態模擬器親手驗證公式由來。 | 互動滑桿、視覺矩陣、觀念快速 Checkpoint |
| **Level 1** | **核心觀念選擇 (Core MCQ)** | 建立核心定義、性質判斷與防踩坑意識。 | 100% 單選題，配備干擾項深度對比詳解 |
| **Level 2** | **基礎手算快打 (Basic Drill)** | 單一公式直代，熟悉計算流程與符號定義。 | 填空輸入題，附「🎲 換一組數字」防死背變形 |
| **Level 3** | **綜合進階實戰 (Advanced)** | 多步驟串接、圖解法頂點求解、條件機率逆向更新。 | 多步驟填空或組合式作答，附分步推導步驟 |
| **Level 4** | **魔王題型變形 (Boss Challenge)** | 作業大題、連比例限制式建模、敏感度邊界反推。 | 深度結構化填空，提供完整推導長文與勘誤提示 |

### 2. 作答判定與彈性容錯機制
- **防禦輸入過濾**：自動呼叫 `parseDefensiveNumeric()` 清洗輸入字串。
- **三道防線判定**：
  1. *第一道（精確比對）*：若輸入與真實值差值小於 $10^{-6}$，判定正確。
  2. *第二道（絕對容錯）*：若差值在指定公差範圍內（如 $\pm 0.05$），判定正確。
  3. *第三道（相對容錯）*：若為大數（$|v| > 10$），且相對誤差 $\le 1\%$，判定正確。
- **回饋對話框 (Feedback Modal)**：
  - 正確時：給予即時正向回饋、標註掌握度提升、並展示標準推導步驟以供覆核。
  - 錯誤時：指出可能失誤之處（例如「請檢查是否忘了扣除固定成本」或「請檢查四捨五入位數」），並鼓勵再次嘗試或點擊看提示。

### 3. 衝刺救急與弱點專攻模式
- **🎯 弱點清剿模式 (Focus Weakness Mode)**：
  - 遍歷所有題目，動態篩選出目前狀態為 🟡（需加強）或有被標記星號書籤的題目。
  - 將其組織為專屬測驗隊列，連續推播，直到全部攻克轉為 🟢（已精通）。
- **⚡ 考前衝刺救急包 (Quick Cram Mode)**：
  - 當學生即將進考場時，系統跳過作答界面，直接將所有曾答錯題目的「必背核心公式」、「口訣記法」與「教材勘誤重點」匯集成一張長條卡片清單，便於快速滑動瀏覽。

---

## 第 3 層：狀態管理與雙層數據層 (State & Data Layer)

### 1. 雙層解耦架構實作細節
在 `questions.js` 中嚴格分離：
```javascript
// 1. 靜態種子資料 (教材原始題)
const RAW_QUESTIONS = [
  {
    id: "u1_l2_q1",
    unit: 1,
    level: 2,
    type: "numeric",
    title: "SMC 相似度係數計算",
    givenData: { a: 15, b: 5, c: 10, d: 70 },
    questionText: "已知兩客戶在 100 項商品中之共同購買狀態如下，請計算其 SMC 相似度：",
    formula: "SMC = \\frac{a + d}{a + b + c + d}",
    answer: 0.85,
    tolerance: 0.02,
    unitSuffix: "",
    steps: [
      "1. 代入公式：SMC = (15 + 70) / (15 + 5 + 10 + 70)",
      "2. 85 / 100 = 0.85"
    ]
  }
];

// 2. 純函數隨機變形器 (🎲 換一組數字)
const DYNAMIC_GENERATORS = {
  "u1_l2_q1": function() {
    // 隨機生成合理整數且分母湊成 100
    const a = Math.floor(Math.random() * 15) + 10;
    const b = Math.floor(Math.random() * 10) + 5;
    const c = Math.floor(Math.random() * 10) + 5;
    const d = 100 - (a + b + c);
    const ans = (a + d) / 100;
    
    // 產業情境隨機抽樣
    const scenarios = ["電商會員購物籃分析", "連鎖量販店生鮮購買紀錄", "串流影音平台觀看清單"];
    const scenario = scenarios[Math.floor(Math.random() * scenarios.length)];
    
    return {
      scenarioTag: scenario,
      givenData: { a, b, c, d },
      answer: ans,
      steps: [
        `1. 代入公式：SMC = (${a} + ${d}) / 100`,
        `2. 計算結果 = ${ans.toFixed(2)}`
      ]
    };
  }
};
```

### 2. 狀態管理器 API (`storage.js`)
提供純前端 LocalStorage 介面：
- `getProgress(questionId)`：獲取單題作答歷史與掌握度。
- `recordAnswer(questionId, isCorrect, peekedHint)`：更新掌握度狀態機。
- `toggleBookmark(questionId)`：切換星號追蹤。
- `getOverallStats()`：即時計算全站總題數、已精通數、需加強數與全域掌握百分比。
- `exportData()`：產出 Base64 或 JSON 檔案供使用者下載。
- `importData(jsonString)`：驗證格式後載入並覆蓋現有進度。
