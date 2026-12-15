# 技能自動優化與跨模組連動協定（Evolution Protocol — 完整版）

> **按需載入原則（Zero Daily Overhead）**：日常幫使用者生成學習網站（Phase 1～4）時**嚴禁主動讀取本檔案**，以免浪費注意力與 Token；僅於網站交付並驗收完畢、準備執行結案進化（Step E1～E3）時才開啟。

---

## 一、作業不打斷原則（Capture）

在 Phase 1～4 生成學習網站的過程中，若發現任何可改良之處（例如新的學科題型、互動元件設計、KaTeX 公式防呆規則、或跨學科泛用性缺口）：

1. **只寫暫存，絕不中斷主流程**：靜默追加一列至 `generated_studios/_pending_skill_inspirations.md`，並僅於回覆結尾附註一行提示：
   > *（💡 已記錄至靈感暫存檔，待學習網站交付驗收後再一併評估升級）*
2. **嚴禁中途私自改寫技能檔或模板**。
3. **統一暫存表格格式**：
   ```markdown
   | 編號 | 來源情境 | 建議類別 (FR-*) | 目標檔案 | 觀察痛點與具體改良構想 |
   | :--- | :--- | :--- | :--- | :--- |
   | #01 | 微積分示範站 | FR-VIS | references/visual_interaction_guide.md | 函數圖形滑桿微元件 |
   ```

**建議類別對照表（與 `.github/ISSUE_TEMPLATE/` 及 `report_skill_feedback.py` 同步）**：
* `FR-FLOW`：教材核對與藍圖協商流程
* `FR-PED`：題型階梯、教學法與防死背設計
* `FR-VIS`：互動元件與公式／介面排版
* `FR-CODE`：純前端模板與驗證腳本品質
* `FR-DOC`：技能文件與使用體驗
* `FR-BUG`：異常與防呆缺口
* `FR-CASE`：實戰科目案例與魔改分享

---

## 二、網站交付後之結案進化三步驟（Step E1 ～ Step E3）

### Step E1：結案彙整與三選一分流
當網站已通過 `verification_harness/run_harness.py` 並交付使用者驗收後，讀取 `generated_studios/_pending_skill_inspirations.md` 列出所有靈感，詢問使用者：
1. **升級本機技能庫**（進入 Step E2 → Step E3）。
2. **一鍵回饋給原作者上游倉庫**（呼叫 [`../scripts/report_skill_feedback.py`](../scripts/report_skill_feedback.py) 送出至 `markyang20040112-source/study-studio` Issues，支援 `gh` CLI／匿名 Webhook／預填網址三通道）：
   * **送出前必須先友善詢問以下 3 項選填問題（不強迫填寫，以免匿名送出後作者無法回頭請教）**：
     1. 是否願意附上產出的網站或魔改後的技能連結？（`--showcase-url`）
     2. 是否願意留下聯絡方式（例如 GitHub ID 或 Email），方便作者進一步請教？（`--contact`）
     3. 若作者希望吸收參考，是否願意接受聯繫並分享優化後的技能檔或網站？（`--open-to-share yes|ask|no`）
   ```bash
   python .agents/skills/eduweb-generator/scripts/report_skill_feedback.py \
     --file generated_studios/_pending_skill_inspirations.md \
     --category FR-FLOW \
     --showcase-url "<選填作品或魔改倉庫網址>" \
     --contact "<選填聯絡方式>" \
     --open-to-share ask
   ```
3. **標記暫緩 `[DEFERRED]` 或捨棄**（保留於暫存檔或立即刪除）。

### Step E2：查證依據與修改提案（核准前不動手）
針對使用者同意升級本機技能庫的條目：
1. 查證 [`../THEORY_ARCHIVE.md`](../THEORY_ARCHIVE.md) 或軟體工程／教學設計依據，避免堆疊互相衝突的規則。
2. 向使用者具體回報：**「(1) 實證依據、(2) 預計修改哪些檔案與改動內容」**，待使用者明確同意後再進入 Step E3。

### Step E3：無損寫入、跨檔連動（Ripple-Sync）與暫存歸零
1. **理論與規則分離寫入**：方法論依據補入 `THEORY_ARCHIVE.md`，實作規則寫入對應單一職責檔（不重複抄寫跨檔規則）。
2. **跨檔強制連動檢查清單（Ripple-Sync Checklist）**：
   * 若改動**前端架構、CSS 互動規格或數值解析邏輯** ➔ 必須同步檢查 [`./STUDIO_ENGINE_ARCHITECTURE.md`](./STUDIO_ENGINE_ARCHITECTURE.md)、[`../templates/template_spa/`](../templates/template_spa/) 與 [`../verification_harness/test_input_parser.py`](../verification_harness/test_input_parser.py)。
   * 若改動**題型結構或動態隨機生成規格** ➔ 必須同步檢查 [`../references/dynamic_generator_recipes.md`](../references/dynamic_generator_recipes.md) 與 [`../verification_harness/audit_generators.py`](../verification_harness/audit_generators.py)。
   * 若改動**流程階段或文件名稱** ➔ 必須同步檢查 [`../SKILL.md`](../SKILL.md) 檔案地圖表。
3. **強制回歸驗證**：執行全套品質安全網確認全數通過：
   ```bash
   python .agents/skills/eduweb-generator/verification_harness/run_harness.py
   ```
4. **暫存檔歸零清理**：寫入並驗證通過後，立即從 `generated_studios/_pending_skill_inspirations.md` 移除已結案條目；若無任何剩餘條目（或僅有已遭否決項），**當下立即刪除 `_pending_skill_inspirations.md`**，保持工作區 100% 潔淨。
