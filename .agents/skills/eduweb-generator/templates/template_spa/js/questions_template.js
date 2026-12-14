/**
 * EduWeb Studio Template: questions_template.js
 * 雙層解耦資料架構範本：靜態種子層 (RAW_QUESTIONS) + 純函數動態隨機層 (DYNAMIC_GENERATORS)
 */

const COURSE_UNITS = [
  { id: 1, name: "單元一：基礎觀念與度量指標" },
  { id: 2, name: "單元二：核心最佳化與限制式建模" },
  { id: 3, name: "單元三：不確定性條件決策分析" }
];

/**
 * 1. 靜態題庫種子層 (RAW_QUESTIONS)
 * 保留教材/作業之原始經典題目與數值
 */
const RAW_QUESTIONS = [
  // --- 單元一 Level 1 觀念單選題 ---
  {
    id: "u1_l1_q1",
    unit: 1,
    level: 1,
    type: "mcq",
    title: "相似度指標特性判斷",
    questionText: "在處理高維稀疏資料（例如電商會員購物籃，未買項目佔 99%）時，為何 Jaccard 係數比 SMC（Simple Matching Coefficient）更具辨識力？",
    options: [
      { id: "A", text: "Jaccard 在分子分母中均剔除了兩者皆未出現（雙 0）的無資訊項目", isCorrect: true },
      { id: "B", text: "Jaccard 賦予雙 0 項目更高的權重，防止數值偏低", isCorrect: false, explanation: "錯誤！Jaccard 核心精髓正是拿掉雙 0 (d)，而非增加權重。" },
      { id: "C", text: "SMC 僅能用於連續數值變數，無法計算二元變數", isCorrect: false, explanation: "錯誤！SMC 本身就是為二元（0/1）屬性設計的匹配係數。" },
      { id: "D", text: "Jaccard 數值範圍介於 -1 到 +1，比 SMC 更寬廣", isCorrect: false, explanation: "錯誤！Jaccard 與 SMC 數值範圍均落在 [0, 1] 之間。" }
    ],
    hint: "回想公式：$SMC = \\frac{a+d}{a+b+c+d}$，而 $Jaccard = \\frac{a}{a+b+c}$。注意 $d$（雙 0 項目）的影響。",
    steps: [
      "1. 在巨量商品目錄中，未買項目 $d$ 往往數以萬計。",
      "2. SMC 因分子分母皆包含 $d$，會使結果虛高至 0.99 以上，失去區別度。",
      "3. Jaccard 排除 $d$，專注於有共同購買行為的項目，故更具商業意義。"
    ]
  },

  // --- 單元一 Level 2 基礎手算打底題 (支援動態變形) ---
  {
    id: "u1_l2_q1",
    unit: 1,
    level: 2,
    type: "numeric",
    title: "Jaccard 相似度係數計算",
    questionText: "已知兩名用戶在 100 項商品中之共同購買狀態如下，請計算其 Jaccard 相似度係數（四捨五入至小數點後兩位）：",
    givenData: { a: 12, b: 8, c: 5, d: 75 },
    formula: "Jaccard = \\frac{a}{a + b + c}",
    answer: 0.48,
    tolerance: 0.02,
    unitSuffix: "",
    hint: "注意：Jaccard 公式中不包含雙 0 項目 $d$！",
    steps: [
      "1. 代入公式：Jaccard = 12 / (12 + 8 + 5)",
      "2. 計算分母：12 + 8 + 5 = 25",
      "3. 12 / 25 = 0.48"
    ]
  },

  // --- 單元二 Level 2 基礎手算題 (線性規劃斜率計算) ---
  {
    id: "u2_l2_q1",
    unit: 2,
    level: 2,
    type: "numeric",
    title: "目標函數等收益線斜率計算",
    questionText: "已知極大化線性規劃問題之目標函數為 $\\max Z = c_1 x_1 + c_2 x_2$。若將 $x_1$ 繪於橫軸、$x_2$ 繪於縱軸，求目標等值線之斜率 $m$：",
    givenData: { c1: 60, c2: 40 },
    formula: "m = -\\frac{c_1}{c_2}",
    answer: -1.5,
    tolerance: 0.01,
    unitSuffix: "",
    hint: "將目標式改寫為斜截式：$x_2 = -\\frac{c_1}{c_2} x_1 + \\frac{Z}{c_2}$。",
    steps: [
      "1. 目標函數 Z = 60*x1 + 40*x2",
      "2. 40*x2 = -60*x1 + Z  =>  x2 = -(60/40)*x1 + Z/40",
      "3. 斜率 m = -60 / 40 = -1.5"
    ]
  }
];

/**
 * 2. 純函數動態隨機層 (DYNAMIC_GENERATORS)
 * 當使用者點擊「🎲 換一組數字」時呼叫，即時生成物理合理之數值與步驟
 */
const DYNAMIC_GENERATORS = {
  // 單元一 Level 2 Jaccard 係數動態生成器
  "u1_l2_q1": function() {
    // 隨機生成漂亮的整數，讓 a + b + c 為 20, 25, 40, 或 50
    const denominators = [20, 25, 40, 50];
    const denom = denominators[Math.floor(Math.random() * denominators.length)];
    
    const a = Math.floor(Math.random() * (denom * 0.4)) + 5;
    const b = Math.floor(Math.random() * (denom - a - 3)) + 1;
    const c = denom - (a + b);
    const d = 100 - (a + b + c);
    
    const ans = parseFloat((a / denom).toFixed(2));
    
    const scenarios = ["串流影音觀看喜好", "連鎖零售生鮮購物籃", "醫院門診共病症狀標籤"];
    const scenario = scenarios[Math.floor(Math.random() * scenarios.length)];
    
    return {
      scenarioTag: scenario,
      givenData: { a, b, c, d },
      answer: ans,
      steps: [
        `1. 代入公式：Jaccard = ${a} / (${a} + ${b} + ${c})`,
        `2. 計算分母：${a} + ${b} + ${c} = ${denom}`,
        `3. 計算結果：${a} / ${denom} = ${ans.toFixed(2)}`
      ]
    };
  },

  // 單元二 Level 2 斜率計算動態生成器
  "u2_l2_q1": function() {
    const c2Options = [20, 30, 40, 50];
    const c2 = c2Options[Math.floor(Math.random() * c2Options.length)];
    const factor = (Math.floor(Math.random() * 5) + 2) / 2; // 1.0, 1.5, 2.0, 2.5, 3.0
    const c1 = c2 * factor;
    const ans = parseFloat((-factor).toFixed(2));
    
    return {
      scenarioTag: "製造業產能最適化",
      givenData: { c1, c2 },
      answer: ans,
      steps: [
        `1. 目標函數：Z = ${c1}*x1 + ${c2}*x2`,
        `2. 斜截式斜率公式：m = -(${c1} / ${c2})`,
        `3. 計算結果：m = ${ans.toFixed(2)}`
      ]
    };
  }
};

window.COURSE_UNITS = COURSE_UNITS;
window.RAW_QUESTIONS = RAW_QUESTIONS;
window.DYNAMIC_GENERATORS = DYNAMIC_GENERATORS;
