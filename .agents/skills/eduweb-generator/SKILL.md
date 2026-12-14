---
name: eduweb-generator
description: >-
  Generates interactive educational web applications and exam study studios based on user-provided course materials,
  syllabus, notes, or topics. Enforces a 4-phase pedagogical generation pipeline: (1) Ingestion & Boundary Audit,
  (2) Interactive Consultation & Blueprint Agreement, (3) Modular Zero-Backend Implementation, and
  (4) Automated Verification Harness. Activate whenever a user wants to create, scaffold, or design an interactive
  learning website, exam review tool, or educational web app.
---

# 互動學習網站智慧生成技能 — 總控台與路由指南 (Master Router & File Map)

> [!IMPORTANT]
> **三大核心運作鐵律**：
> 1. **階段邊界隔離鐵律（Phase Boundary Iron Rule）**：當使用者提供教材或提出想要學習的內容時，**絕對禁止**跳過前兩階段直接生成完整的 HTML/JS 代碼！必須先完成 Phase 1 邊界審查與 Phase 2 藍圖協商，獲得使用者明確同意後方可進入 Phase 3 代碼生成。
> 2. **雙層數據解耦鐵律（Two-Layer Decoupling）**：動態題庫生成必須遵守 `RAW_QUESTIONS`（固定原題種子）與 `DYNAMIC_GENERATORS`（純函數隨機變形器）解耦，支援多產業情境輪替與蒙地卡羅驗證。
> 3. **靈感生命週期鐵律（Capture $\rightarrow$ Apply $\rightarrow$ Delete）**：執行過程中產生的技能優化靈感，統一寫入 `generated_studios/_pending_skill_inspirations.md`，成果交付驗收完畢後再查證並升級至技能庫，升級完畢**立即刪除暫存檔**，嚴禁中途脫軌改檔！

---

## 🗺️ 一、 全專案檔案地圖與單一職責分工表 (File Architecture & Single Responsibility Map)

本技能庫採**「單一事實來源（SSOT）＋按需載入（Lazy Loading）」**設計，每個檔案僅負責單一明確維度，**嚴禁跨檔重複抄寫規則或一次讀取全部檔案**：

| 檔案路徑 | 唯一職責說明（Single Responsibility） | 開啟時機（When to Read） |
| :--- | :--- | :--- |
| **[`SKILL.md`](./SKILL.md)**<br>*(本檔案 — 總控台)* | 四階段生成管線總控台、`generated_studios/` 歸檔規範、Git 隔離與推送指南、靈感生命週期唯一權威定義。 | 技能啟動時預設載入。 |
| **[`THEORY_ARCHIVE.md`](./THEORY_ARCHIVE.md)** | 板書第一憲法、雙層解耦、KaTeX 雙重跳脫、防禦型數值解析器、蒙地卡羅動態題庫防死背等核心方法論封存庫。 | 僅於查證理論出處或技能升級時讀取（**日常嚴禁主動開啟以省注意力預算**）。 |
| **[`phase1_consultation/BLUEPRINT_SPEC_TEMPLATE.md`](./phase1_consultation/BLUEPRINT_SPEC_TEMPLATE.md)** | 網站架構建議書標準模板（含目標受眾、單元規劃、五級階梯題型配比、Given Data 卡片、輸入容錯與符號盤規格）。 | Phase 2 撰寫《網站架構建議書》時開啟。 |
| **[`phase1_consultation/PROMPT_SCRIPTS_CATALOG.md`](./phase1_consultation/PROMPT_SCRIPTS_CATALOG.md)** | 雙向蘇格拉底式引導問答腳本庫（含需求邊界確認、反詰引導、階梯題型確認、視覺互動決策話術）。 | Phase 2 與使用者展開雙向協商時開啟。 |
| **[`docs/STUDIO_ENGINE_ARCHITECTURE.md`](./docs/STUDIO_ENGINE_ARCHITECTURE.md)** | 零依賴純前端互動網站標準 3 層架構規範（展示層 UI、狀態與交互層 Logic、數據與題庫層 Data）。 | Phase 3 規劃代碼組織時參照。 |
| **[`docs/GENERATION_SOP.md`](./docs/GENERATION_SOP.md)** | 四階段標準作業程序操作手冊（教材輸入 $\rightarrow$ 協商 $\rightarrow$ 模組生成 $\rightarrow$ 套件驗證）。 | 詳細執行標準生成工作流時按需參照。 |
| **[`docs/EVOLUTION_PROTOCOL.md`](./docs/EVOLUTION_PROTOCOL.md)** | 技能自動優化協定（作業不打斷暫存、結案 Step E1～E3、跨檔連動檢查與歸零清理）。 | 僅於網站交付後準備結案進化時按需載入（日常嚴禁預讀）。 |
| **[`scripts/check_skill_updates.py`](./scripts/check_skill_updates.py)** | 每 90 天自動節流檢查上游更新，更新前自動備份本地修改且不覆蓋 `generated_studios/`。 | 每次啟用技能時靜默呼叫一次（`--quiet`）。 |
| **[`scripts/report_skill_feedback.py`](./scripts/report_skill_feedback.py)** | 三通道 GitHub Issues 回報工具（`gh` CLI / 匿名 Webhook / 預填網址）。 | 結案 Step E1 彙整回饋至上游倉庫時呼叫。 |
| **[`templates/template_spa/`](./templates/template_spa/)** | 隨插即用的標準 SPA 骨架（語意化 HTML5、自適應 CSS3、響應式狀態機、LocalStorage 持久化）。 | Phase 3 代碼生成時直接複用。 |
| **[`references/architectural_patterns.md`](./references/architectural_patterns.md)** | 前端狀態機、雙模切換（全題庫/弱點清剿/考前救急）、進度匯出匯入架構模式。 | Phase 3 實作高階互動狀態時開啟。 |
| **[`references/dynamic_generator_recipes.md`](./references/dynamic_generator_recipes.md)** | 蒙地卡羅隨機變形器配方集（整除參數組合、多產業情境、防死背洗牌算法）。 | Phase 3 撰寫動態題庫生成器時開啟。 |
| **[`references/visual_interaction_guide.md`](./references/visual_interaction_guide.md)** | 視覺化微元件指引（行最大值光圈、決策矩陣聚焦、互動尺規、動態 Given Data 卡片）。 | Phase 3 設計互動微元件時開啟。 |
| **[`verification_harness/run_harness.py`](./verification_harness/run_harness.py)** | 一鍵品質保證測試套件（KaTeX 定界符對稱性、蒙地卡羅動態題庫隨機性、防禦數值解析極限邊界測試）。 | Phase 4 網站交付驗收前強制執行。 |
| **[`scripts/init_new_repo.ps1`](./scripts/init_new_repo.ps1)**<br>**[`scripts/init_new_repo.sh`](./scripts/init_new_repo.sh)** | 獨立 Git 倉庫初始化精靈（PowerShell / Bash），支援一鍵初始化並推送至使用者指定之全新 GitHub/GitLab 存儲庫。 | 使用者建立好新倉庫時調用。 |
| **[`scripts/export_engine.py`](./scripts/export_engine.py)** | 引擎獨立打包導出工具（支援 ZIP 壓縮打包或複製至指定新專案資料夾）。 | 引擎遷移或離線分發時調用。 |

---

## 🗂️ 二、 學習網站專案自動歸檔規範 (`generated_studios/`)

每次為使用者規劃並生成全新學習網站時，於專案根目錄之 `generated_studios/` 建立獨立資料夾（**嚴禁存入 `.agents/skills/` 內**）：

```text
generated_studios/
└── <YYYYMMDD_主題名稱>/
    ├── 00_course_materials/          # [輸入層] 原始講義、投影片、筆記與教學大綱無損存檔
    ├── 01_blueprint/                 # [架構層] 雙向協商確認之《網站架構建議書》、題型階梯規格與勘誤對照
    └── 02_web_studio/                # [產出層] 開箱即用、零依賴、純前端離線互動網站
        ├── index.html                # 單頁主應用程式 (雙擊可離線秒開)
        ├── css/                      # 樣式表 (main.css, components.css, math.css)
        ├── js/                       # 核心邏輯 (app.js, storage.js, questions.js)
        ├── tests/                    # 該網站專屬之自動化測試套件
        └── README.md                 # 該學習網站專屬介紹與 GitHub Pages 部署指引
```

---

## 🔄 三、 啟動檢查與技能進化協定（按需載入）

1. **每 90 天無損更新檢查（啟動靜默執行）**：每次啟用本技能協助製作學習網站前，背景執行一次：
   ```bash
   python .agents/skills/eduweb-generator/scripts/check_skill_updates.py --quiet
   ```
   未滿 90 天會立即靜默跳過（零延遲）；若滿 90 天且偵測到上游新版本，再簡短詢問使用者是否執行無損更新（更新前會自動備份本地檔案，絕不覆蓋 `generated_studios/`）。
2. **技能優化與回饋閉環（Capture $\rightarrow$ Step E1～E3 $\rightarrow$ Delete）**：執行 Phase 1～4 途中發現可改良之處時，僅靜默暫存至 `generated_studios/_pending_skill_inspirations.md`（嚴禁中斷主流程）；待網站交付驗收後，再開啟 **[`docs/EVOLUTION_PROTOCOL.md`](./docs/EVOLUTION_PROTOCOL.md)** 依 Step E1～E3 查證升級、透過 `report_skill_feedback.py` 回報上游並清空歸零暫存檔。

---

## 📋 四、 四階段標準生成工作流 (4-Phase Pipeline)

```mermaid
flowchart TD
    User["使用者提供教材與需求"] --> Phase1["Phase 1: 教材吸收與板書第一憲法邊界審查"]
    Phase1 --> Phase2["Phase 2: 提出《網站架構建議書》並展開雙向協商"]
    Phase2 --> Decision{"使用者是否確認同意方案？"}
    Decision -->|"否，提出調整需求"| Refine["調整單元結構 / 題型配比 / 視覺微元件"]
    Refine --> Phase2
    Decision -->|"是，明確指示開始生成"| Phase3["Phase 3: 零構建純前端模組化代碼生成"]
    Phase3 --> Phase4["Phase 4: 自動化測試套件驗證 (KaTeX / 蒙地卡羅 / 防禦解析)"]
    Phase4 --> Complete["交付開箱即用、雙擊可開、支援 GitHub Pages 之學習網站"]
```

### Phase 1：教材吸收與板書第一憲法確立
- **板書第一憲法**：審查教材定義，嚴格以授課教師板書/講義為唯一標準，絕不引入外部衝突定義。
- **超綱防禦**：列出教材未考核之複雜枝節（例如決策樹、EVSI），明文宣告予以排除。
- **勘誤對照**：標註官方講義筆誤，建立勘誤表，不靜默修改。

### Phase 2：雙向蘇格拉底式架構協商
- 依據 `phase1_consultation/BLUEPRINT_SPEC_TEMPLATE.md` 撰寫《網站架構建議書》。
- 依據 `phase1_consultation/PROMPT_SCRIPTS_CATALOG.md` 提出 2~3 個關鍵高價值決策點進行對話。
- **嚴格禁令**：使用者未明確確認前，**嚴禁進入 Phase 3 撰寫代碼**！

### Phase 3：模組化純前端代碼生成
- 技術棧：純 Vanilla JS + Modern CSS3 + KaTeX CDN，支援離線雙擊開啟。
- 數據架構：`RAW_QUESTIONS`（固定原題）+ `DYNAMIC_GENERATORS`（純函數隨機變形器）。
- 防呆標準：KaTeX 雙反斜線跳脫、防禦型數值解析器（全形/千分位/單位清洗）、選項洗牌與干擾項盲點反饋、三色掌握度持久化。

### Phase 4：自動化測試套件驗證
- 執行 `verification_harness/run_harness.py` 驗收：
  1. `audit_math_delimiters.py`：公式定界符對稱性與跳脫稽核。
  2. `audit_generators.py`：動態題庫蒙地卡羅 50~100 次隨機性檢驗。
  3. `test_input_parser.py`：30 項極限輸入邊界與跨語言對齊測試。
