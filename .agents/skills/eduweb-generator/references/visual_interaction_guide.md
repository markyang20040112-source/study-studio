# 視覺微元件與互動圖解實作手冊 (Visual Interaction Guide)

本文件提供 EduWeb 學習引擎所支援之純前端互動視覺微元件的代碼配方與數學規範。

---

## 一、 板書百分位數動態尺規 (Percentile Dynamic Ruler)

### 1. 課堂板書公式憲法
$$L_x = \frac{x}{100}(n - 1) + 1$$
若 $L_x$ 不是整數，令 $k = \lfloor L_x \rfloor$，$d = L_x - k$：
$$\text{Value} = Y_k + d \cdot (Y_{k+1} - Y_k)$$

### 2. SVG 與 DOM 實作
```html
<div class="percentile-explorer">
  <div class="control-row">
    <label for="pSlider">滑動設定百分位數 \(x\%\)：<span id="pValText">75%</span></label>
    <input type="range" id="pSlider" min="1" max="99" value="75" class="slider-full">
  </div>
  
  <div class="ruler-container">
    <svg id="rulerSvg" width="100%" height="90" viewBox="0 0 600 90">
      <!-- 基準刻度軸線 -->
      <line x1="40" y1="50" x2="560" y2="50" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
      <!-- 資料點標記 (由 JS 動態生成圓點與數字標籤) -->
      <g id="dataPointsGroup"></g>
      <!-- 動態百分位數游標指針 (隨 slider 橫向滑動) -->
      <g id="rulerCursor" transform="translate(430, 50)">
        <polygon points="0,-18 -8,-32 8,-32" fill="#ef4444"/>
        <line x1="0" y1="-18" x2="0" y2="18" stroke="#ef4444" stroke-width="2" stroke-dasharray="3 2"/>
        <text x="0" y="-36" text-anchor="middle" fill="#ef4444" font-weight="bold" font-size="12">Lx = 7.75</text>
      </g>
    </svg>
  </div>
  
  <div class="interpolation-box" id="interpolationBox">
    <strong>線性內插計算分解：</strong>
    $$Y_7 = 52,\quad Y_8 = 58,\quad d = 0.75$$
    $$\text{Value} = 52 + 0.75 \times (58 - 52) = 56.5$$
  </div>
</div>
```

---

## 二、 報酬矩陣轉遺憾值矩陣光圈演繹 (Payoff to Regret Transformation)

### 1. CSS 聚焦點亮樣式 (Spotlight Glow)
```css
/* 當前自然狀態最大值光圈 */
.col-max-highlight {
  background-color: #fef08a !important; /* Amber-200 */
  box-shadow: 0 0 0 2px #eab308, 0 0 12px rgba(234, 179, 8, 0.4);
  font-weight: 700;
  color: #713f12;
  position: relative;
}

/* 遺憾矩陣最終勝出最佳方案 */
.minimax-winner {
  background-color: #d1fae5 !important; /* Emerald-100 */
  box-shadow: 0 0 0 2px #10b981, 0 0 12px rgba(16, 185, 129, 0.4);
  font-weight: 700;
  color: #065f46;
}
```

### 2. 兩步驟切換按鈕控制器
```javascript
function toggleRegretMatrix(step) {
  const container = document.getElementById('decisionMatrixContainer');
  if (step === 'payoff') {
    container.innerHTML = renderPayoffTableWithColumnMax();
  } else {
    container.innerHTML = renderRegretTableWithMinimaxWinner();
  }
  // 重新渲染 KaTeX 標籤
  renderMathInElement(container);
}
```

---

## 三、 線性規劃敏感度斜率安全錐體 (LP Slope Safe Cone)

### 1. 互動原理
在二維 LP 中，目標函數 $Z = c_1 x_1 + c_2 x_2$ 的等收益線斜率為 $m = -\frac{c_1}{c_2}$。
若最佳解落在兩約束線的交界頂點，則只有當目標函數斜率脫離這兩條約束線的斜率範圍時，最佳解頂點才會發生轉移。

### 2. SVG 角度旋轉展示
```html
<svg id="lpSensitivitySvg" width="100%" height="260" viewBox="0 0 400 260">
  <!-- 座標軸與可行解多邊形 -->
  <polygon points="50,220 280,220 220,90 110,90 50,150" fill="#e0e7ff" stroke="#6366f1" stroke-width="2"/>
  
  <!-- 相鄰兩約束條件的斜率安全錐形扇區 -->
  <path d="M 220,90 L 320,40 A 100 100 0 0 1 350,160 Z" fill="rgba(16, 185, 129, 0.15)" stroke="#10b981" stroke-dasharray="4 2"/>
  
  <!-- 動態旋轉的目標函數等值線 (由 JS 依 slider 旋轉角度) -->
  <line id="objectiveLine" x1="120" y1="40" x2="320" y2="140" stroke="#ef4444" stroke-width="3"/>
  
  <!-- 最佳頂點標記 -->
  <circle cx="220" cy="90" r="6" fill="#ef4444"/>
  <text x="230" y="85" font-weight="bold" fill="#0f172a">Optimal (x1*, x2*)</text>
</svg>
```
此微元件能讓學生親自拖拉滑桿旋轉斜率，直觀理解「$c_1$ 在什麼範圍內變動，頂點不會跑掉」的深刻幾何意涵。
