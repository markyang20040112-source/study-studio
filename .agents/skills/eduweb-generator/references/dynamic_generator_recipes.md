# 動態題庫與情境輪替配方手冊 (Dynamic Generator Recipes)

本手冊提供在 `DYNAMIC_GENERATORS` 中撰寫動態參數隨機變形器（🎲 換一組數字）時的實戰程式碼模式與防雷要點。

---

## 一、 純函數隨機變形器的四大鐵則

1. **零外部依賴 (Zero Side-Effects)**：函數內部不得修改全域變數或 DOM，僅回傳包含新數值與新解答的物件。
2. **數值整潔性 (Clean Numbers Guarantee)**：隨機抽樣的除數必須能被整除，或其結果四捨五入至小數後 2~4 位仍保持高精度，**嚴禁**出現除以 7 或除以 13 產生無限循環小數的情況。
3. **商業與物理真實性**：機率和必為 1、成本非負、折現率介於 $1\% \sim 15\%$、頂點坐標落在第一象限。
4. **多產業情境輪替 (Cross-Industry Scenarios)**：每次隨機抽取不同產業的故事背景，防止學生藉由關鍵字死背答案數字。

---

## 二、 產業情境輪替範本庫

```javascript
const INDUSTRY_SCENARIO_POOLS = {
  // 適用於：相似度、二元指標、推薦系統
  binaryMatching: [
    { tag: "電商購物籃", userA: "會員甲", userB: "會員乙", itemType: "購買品類", action: "購買" },
    { tag: "串流影劇", userA: "用戶 A", userB: "用戶 B", itemType: "電影標籤", action: "點擊觀看" },
    { tag: "醫療診斷", userA: "病患 101", userB: "病患 102", itemType: "生化症狀", action: "確診呈現" },
    { tag: "資安日誌", userA: "終端伺服器 X", userB: "終端伺服器 Y", itemType: "異常告警代碼", action: "觸發記錄" }
  ],
  
  // 適用於：線性規劃、產能分配、混合問題
  linearOptimization: [
    { tag: "晶圓代工廠", prodA: "5nm 晶片", prodB: "12nm 晶片", res1: "光刻機時數", res2: "潔淨室產能" },
    { tag: "綠色能源廠", prodA: "高容量儲能槽", prodB: "輕量化動力電池", res1: "稀土提煉量", res2: "組裝線工時" },
    { tag: "精密航太", prodA: "衛星推進閥門", prodB: "無人機感測儀", res1: "CNC 銑床工時", res2: "真實驗證艙時數" },
    { tag: "連鎖餐飲物流", prodA: "即食冷凍餐盒", prodB: "常溫烘焙組合", res1: "低溫冷鏈艙容", res2: "中央廚房熟成工時" }
  ],
  
  // 適用於：決策理論、報償矩陣、機會損失
  decisionPayoff: [
    { tag: "半導體擴產", act1: "自建十二吋廠", act2: "委託晶圓代工", act3: "技術授權", s1: "全球車用晶片大缺貨", s2: "需求平穩", s3: "半導體景氣寒冬" },
    { tag: "航空運力調度", act1: "採購長程廣體客機", act2: "租賃中程窄體客機", act3: "全面外包包機", s1: "疫後報復性旅遊激增", s2: "商務差旅持平", s3: "油價暴漲客流暴跌" },
    { tag: "生技新藥研發", act1: "啟動全球三期臨床", act2: "區域授權早期變現", act3: "終止研發轉賣專利", s1: "FDA 一次性特急批准", s2: "需補件附帶條件通過", s3: "未達顯著療效終點" }
  ]
};
```

---

## 三、 常見題型變形器實作配方

### 配方 1：整數比率控制（以百分位數為例）
```javascript
function generatePercentileDynamic() {
  // 1. 確保數據個數 n 在 8~12 之間
  const n = 10;
  // 2. 隨機生成遞增整數數列
  let current = Math.floor(Math.random() * 20) + 10;
  const data = [current];
  for (let i = 1; i < n; i++) {
    current += Math.floor(Math.random() * 8) + 2; // 嚴格單調遞增
    data.push(current);
  }
  
  // 3. 隨機選取百分位數 x (如 25, 40, 75, 80)
  const percentiles = [25, 40, 50, 75, 80];
  const p = percentiles[Math.floor(Math.random() * percentiles.length)];
  
  // 4. 板書嚴格公式計算
  const Lx = (p / 100) * (n - 1) + 1;
  const k = Math.floor(Lx);
  const d = Lx - k;
  const val = data[k - 1] + d * (data[k] - data[k - 1]);
  
  return {
    givenData: { data, p, n },
    answer: parseFloat(val.toFixed(2)),
    steps: [
      `1. 計算位置指標：Lx = (${p} / 100) * (${n} - 1) + 1 = ${Lx.toFixed(2)}`,
      `2. 整數部分 k = ${k}，小數內插分量 d = ${d.toFixed(2)}`,
      `3. 第 ${k} 項為 ${data[k - 1]}，第 ${k+1} 項為 ${data[k]}`,
      `4. 線性內插值 = ${data[k - 1]} + ${d.toFixed(2)} * (${data[k]} - ${data[k - 1]}) = ${val.toFixed(2)}`
    ]
  };
}
```

### 配方 2：貝氏定理先驗與條件機率無瑕變形
```javascript
function generateBayesDynamic() {
  // 先驗機率 P(A)
  const pA = (Math.floor(Math.random() * 5) + 2) / 10; // 0.2, 0.3, 0.4, 0.5, 0.6
  const pNotA = parseFloat((1 - pA).toFixed(1));
  
  // 敏感度 Sensitivity = P(B|A)
  const pB_given_A = (Math.floor(Math.random() * 4) + 6) / 10; // 0.6, 0.7, 0.8, 0.9
  
  // 偽陽性率 False Positive = P(B|~A)
  const pB_given_notA = (Math.floor(Math.random() * 3) + 1) / 10; // 0.1, 0.2, 0.3
  
  // 全機率 P(B)
  const pB = (pA * pB_given_A) + (pNotA * pB_given_notA);
  
  // 逆向條件機率 P(A|B)
  const pA_given_B = (pA * pB_given_A) / pB;
  
  return {
    givenData: { pA, pNotA, pB_given_A, pB_given_notA },
    answer: parseFloat(pA_given_B.toFixed(4)),
    tolerance: 0.005,
    steps: [
      `1. 計算全機率 P(B) = P(A)*P(B|A) + P(~A)*P(B|~A) = (${pA}*${pB_given_A}) + (${pNotA}*${pB_given_notA}) = ${pB.toFixed(4)}`,
      `2. 代入貝氏定理：P(A|B) = [P(A)*P(B|A)] / P(B) = ${(pA*pB_given_A).toFixed(4)} / ${pB.toFixed(4)}`,
      `3. 計算結果 = ${pA_given_B.toFixed(4)}`
    ]
  };
}
```
