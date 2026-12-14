# 智慧學習網站生成方法論與結晶法則 (Methodology & Hard-Won Lessons)

> **前言**：本文件記錄了在「商業分析計算題考試互動複習系統」開發過程中，經歷多次迭代、除錯、板書對齊與防呆加固後提煉出的黃金準則。任何由此引擎生成的教育網站，均須嚴格依循本文件規範。

---

## 一、 板書第一憲法與教材邊界防禦 (Blackboard Constitution)

在學術與專業考試輔導中，「模型自行發揮的正確解法」往往是學生的「考場災難」。不同教授、教科書對同一個統計量或演算法常有不同定義。

### 1. 邊界鐵律 (Syllabus Boundary Defense)
- **課堂板書最高優先級**：當教材投影片與課堂黑板板書衝突時，**板書勝出**。
- **嚴格排除超綱模型**：例如在商業分析決策單元中，課堂明確規定「不考決策樹（Decision Tree）與 EVSI（完全資訊期望價值）」，若模型在生成時熱心加入決策樹計算，會嚴重誤導學生複習重心。
- **經典範例：百分位數（Percentile）計算定義**：
  - 統計套件常見定義有 9 種（Excel `PERCENTILE.EXC` vs `PERCENTILE.INC`、R、Python NumPy 等）。
  - 本課程板書明文確立標準公式：
    $$L_x = \frac{x}{100}(n - 1) + 1$$
    若 $L_x$ 非整數，則依小數點部分進行**嚴格線性內插（Linear Interpolation）**。
  - **禁令**：生成網站的判定邏輯與解析必須 100% 採用此特定公式，禁止使用四捨五入直接取位或通用套件預設公式。

### 2. 勘誤誠實展示機制 (Explicit Errata Spotlight)
- 若官方講義或作業解答出現筆誤（例如作業解答中算錯機率或未化簡為最簡比例），系統不得靜默掩蓋或私自更正，而必須以「💡 官方講義/作業勘誤提示」專用標籤呈現：
  - 清晰列出「原講義印製之數據」與「數學嚴謹推導之正確數值」。
  - 說明考試時教授評分之偏好（例如：若教授上課已口頭勘誤，以勘誤後數值為準；若教授要求照表代入，提供對應提醒）。

---

## 二、 雙層解耦數據架構 (Two-Layer Decoupled Data Architecture)

為了同時兼顧「課堂原始經典題目（含教授指定情境與原始解答）」與「防死背動態換數字刷題」，系統資料庫必須採取雙層架構：

```
                    ┌──────────────────────────────────────────────┐
                    │               題目卡片 (UI 元件)              │
                    └──────────────────────┬───────────────────────┘
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼                                     ▼
            [靜態種子層 RAW_QUESTIONS]             [純函數隨機層 DYNAMIC_GENERATORS]
            - 保留作業/講義原始原題數值               - 點擊「🎲 換一組數字」即時調用
            - 固定 Given Data 參數                 - 隨機生成合理範圍整數/浮點數
            - 預設標準答案與對應詳解                 - 產業情境輪替 (零售/晶圓/物流/金融)
            - 確保初次進入完全對齊教材               - 動態即時計算正確答案與步驟數值
```

### 1. 靜態種子層 (`RAW_QUESTIONS`)
- 每一題擁有唯一靜態 ID（如 `u1_l2_q1`、`u3_l4_q2`）。
- 完整包含：題目文字、Given Data 結構化參數、提示公式（Hints）、解答數值（Answer）、步驟詳解（Steps）、單元編號與所屬層級（Level 0~4）。

### 2. 純函數隨機變形層 (`DYNAMIC_GENERATORS`)
- 對於計算型題目（Level 2 打底題、Level 3 綜合題、Level 4 魔王變形題），在 `DYNAMIC_GENERATORS` 物件中以同名 ID 定義一個**純函數（Pure Function）**。
- **純函數要求**：
  1. 輸入無外部依賴。
  2. 隨機數挑選必須保證**物理/商業合理性**（例如機率總和必為 1、成本必為正數、約束線在第一象限必有交點）。
  3. 隨機數計算出的結果必須是**漂亮數值**（例如整除、或四捨五入至小數點後 2~4 位仍保持精確，不可產生無限循環不合理小數）。
  4. **產業情境輪替矩陣**：每次隨機抽取不同產業故事背景（例如：超商進貨、半導體晶圓測試、航空機位超賣、生技疫苗臨床），防止學生以情境關鍵字死記答案。

---

## 三、 全維度防禦型數值輸入解析器 (Defensive Numeric Parsing)

線上學習網站最常發生的「使用者體驗崩潰」，就是學生明明算對了，卻因為輸入法切換成全形、手滑多打了百分比符號、或是習慣加入千分位逗號而被系統直接判定錯誤。

### 1. 全維度防禦清理管道 (Sanitization Pipeline)
所有使用者輸入必須經過以下 10 步驟管線過濾後才進行數值比對：
```javascript
function parseDefensiveNumeric(inputStr, unitSuffix) {
  if (typeof inputStr !== 'string') return NaN;
  let s = inputStr.trim();
  if (!s) return NaN;

  // 1. 全形轉半形 (Full-width to Half-width)
  s = s.replace(/[\uFF01-\uFF5E]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0xfee0));

  // 2. 全形空白 (\u3000) 轉半形
  s = s.replace(/\u3000/g, ' ');

  // 3. 標準化各種負號與破折號 (\u2212, \u2013, \u2014, \uFE63) 為 ASCII - (KaTeX 公式相容)
  s = s.replace(/[\u2212\u2013\u2014\uFE63]/g, '-').trim();

  // 4. 剝離貨幣符號 ($, NT$, ￥, €, £)
  s = s.replace(/^(?:NT\$|\$|¥|€|£)\s*/i, '');

  // 5. 剝離中文計量單位 (萬元, 萬, 元, 筆, 個, 人, 次, 間, 組) 及題目自訂 unitSuffix
  if (unitSuffix && unitSuffix.trim() && unitSuffix.trim() !== '%') {
    const esc = unitSuffix.trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    s = s.replace(new RegExp(esc + '$', 'i'), '').trim();
  }
  s = s.replace(/(?:萬元|萬|元|筆|個|人|次|間|組)$/, '').trim();

  // 6. 標記並剝離結尾百分比符號 %
  if (s.endsWith('%')) {
    s = s.slice(0, -1).trim();
  }

  // 7. 移除千分位逗號與多餘空白
  s = s.replace(/,/g, '').replace(/\s+/g, '');

  // 8. 支援分數格式輸入 (例如 14/15 或 1/2)
  if (s.includes('/')) {
    const parts = s.split('/');
    if (parts.length === 2) {
      const numPart = parts[0].trim();
      const denPart = parts[1].trim();
      if (/^[-+]?\d+(?:\.\d+)?$/.test(numPart) && /^[-+]?\d+(?:\.\d+)?$/.test(denPart)) {
        const num = parseFloat(numPart);
        const den = parseFloat(denPart);
        if (den !== 0 && isFinite(num) && isFinite(den)) {
          return num / den;
        }
      }
    }
    return NaN;
  }

  // 9. 嚴格格式驗證：杜絕 "12abc" 或 "1.2.3" 被 parseFloat 靜默截斷誤判
  if (/^[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?$/.test(s)) {
    const val = Number(s);
    return isFinite(val) ? val : NaN;
  }

  return NaN;
}
```

### 2. 三道容錯防線 (Three-Tier Tolerance Engine)
在作答判定時，系統依序套用三道防線：
1. **第一道（精確比對與絕對公差）**：若 $|User - Exact| \le \text{tolerance}$（預設 $\pm 0.05$），判定正確。
2. **第二道（大數相對公差）**：針對大額數值（如 $|Exact| > 10$），若相對誤差 $\le 1\%$，判定正確：
   $$\left|\frac{\text{UserAnswer} - \text{ExactAnswer}}{\text{ExactAnswer}}\right| \le 0.01$$
3. **第三道（百分比與比率小數容許轉換）**：若題目答案為百分比（如 $85\%$，數值為 $85$），而學生輸入比率小數 $0.85$（或反之），系統自動進行 $\times 100$ 或 $\div 100$ 的等價比對，避免因單位認知差異造成冤枉扣分。

---

## 四、 兩步驟視覺轉換微元件 (Two-Step Visual Transformations)

複雜計算題如果只給一堆文字詳解，認知負荷過重。本引擎總結出兩大革命性視覺輔助模式：

### 1. 報酬矩陣 $\to$ 機會損失（遺憾值）矩陣光圈演繹 (Payoff to Regret Transformation)
- **學生常見盲點**：算 Minimax Regret 時，分不清是「行最大減自身」還是「列最大減自身」。
- **視覺處方**：
  - 步驟一：展示原始報酬矩陣，並以高亮光圈（Spotlight Glow）鎖定每一自然狀態（行）的**最大值（Column Max）**。
  - 步驟二：動態切換為機會損失矩陣，在每一格清楚標註 $R_{ij} = (\text{ColumnMax}_j) - P_{ij}$。
  - 步驟三：在機會損失矩陣右側列出每一方案的「最大遺憾值（Max Regret）」，並在最後以綠色光環標記出「最小者（Minimax Regret 最佳決策）」。

### 2. 線性規劃斜率旋轉安全夾角錐體 (LP Slope Safe Cone SVG)
- **學生常見盲點**：目標函數係數敏感度分析中，不知道目標線旋轉時「哪個約束條件先破功」。
- **視覺處方**：
  - 繪製互動式 SVG 座標系，標出可行解區域（Feasible Region）與最佳頂點。
  - 將目標函數等收益線以可拖曳或動態切換之角度旋轉。
  - 視覺化標記兩側相鄰邊界的斜率夾角（Safe Cone），清楚展示：只要斜率落在 $[-m_1, -m_2]$ 之間，最佳頂點永不轉移！

---

## 五、 KaTeX 數學定界符與字串跳脫戒律 (KaTeX Discipline)

在前端純 Vanilla JS 環境中，公式渲染錯誤通常來自字串拼接時的跳脫不當。

### 1. 定界符規範
- **行內公式 (Inline)**：嚴格使用單錢字號 `$...$`，中間不可換行。
- **獨立區塊公式 (Display)**：嚴格使用雙錢字號 `$$...$$`，單獨成行。
- **禁止混用**：嚴禁出現 `\(...\)` 或 `\[...\]` 與 `$...$` 交叉使用，以維持自動化稽核套件的統一正則匹配。

### 2. JS 樣板字面值 (Template Literal) 雙重跳脫守則
- 在 JS 字串中輸出 LaTeX 指令時，**反斜線必須寫兩次**：
  - 錯誤：`let s = "$\frac{a}{b}$";`（`\f` 會被解釋為換頁符 Form Feed）。
  - 正確：`let s = "$\\frac{a}{b}$";`。
  - 錯誤：`"$\begin{matrix}$"`（`\b` 會被解釋為倒退鍵 Backspace）。
  - 正確：`"$\\begin{matrix}$"`。

### 3. 渲染防禦封裝
在呼叫 `renderMathInElement` 時，必須配置防禦選項：
```javascript
renderMathInElement(container, {
  delimiters: [
    { left: '$$', right: '$$', display: true },
    { left: '$', right: '$', display: false }
  ],
  throwOnError: false, // 絕不因單一公式語法問題中斷整體 UI 渲染
  errorColor: '#ef4444'
});
```

---

## 六、 選擇題單一真理源與防死背洗牌 (Single Source of Truth)

- **選項防死背洗牌 (Fisher-Yates Shuffle)**：
  - 題庫定義中的 `options` 為陣列，內部每個選項帶有固定標記或原始索引。
  - 每次題目卡片加載時，對選項進行隨機洗牌，但**邏輯判斷必須依據選項唯一 ID 或內容比對**，絕對不能依據渲染後的 `A, B, C, D` 位置判斷！
- **干擾項深度對比回饋 (Distractor Explanations)**：
  - 選擇題不只提供「正確答案詳解」，更必須提供「每個錯誤選項的踩坑原因」：
    - 例如選項 A：「你可能忘了減去固定成本」。
    - 例如選項 B：「這是用 Laplace 準則算出的數值，本題要求的是 Maximax」。
    - 例如選項 C：「這是 SMC 的數值，但本題要求的是 Jaccard 係數（未扣除雙 0 項目）」。
  - 這種深度的回饋機制能將選擇題轉化為強大的觀念診斷器。

---

## 七、 離線優先與三色掌握度持久化 (Three-Tier Mastery)

### 1. 本地儲存架構 (HTML5 LocalStorage)
- 零依賴任何雲端後端資料庫，避免伺服器停機或認證失效導致無法複習。
- 儲存鍵值命名具備版本前綴（例如 `EDUWEB_STUDIO_PROGRESS_V1`）。
- 結構設計：
  ```json
  {
    "version": "1.0",
    "updatedAt": "2026-11-06T14:00:00Z",
    "scores": {
      "u1_l1_q1": { "status": "mastered", "attempts": 1, "bookmarked": false },
      "u2_l2_q3": { "status": "review_needed", "attempts": 3, "peeked": true, "bookmarked": true }
    }
  }
  ```

### 2. 誠實評級三色燈號
- ⚪ **未作答 (Unattempted)**：學生尚未嘗試此題。
- 🟡 **需加強 (Review Needed)**：
  - 首次作答錯誤。
  - 作答前點擊了「💡 提示公式 (Peek Formula)」查看提示。
  - 學生手動標記星號書籤（★）。
- 🟢 **已精通 (Mastered)**：
  - 學生在**未查看提示**的前提下，首次或獨立作答完全正確。

### 3. 一鍵災難恢復與進度分享
- 提供「📥 匯出進度 JSON」與「📤 匯入進度 JSON」功能，學生可在手機、筆電、平板之間無縫轉移複習紀錄。
