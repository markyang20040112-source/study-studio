**繁體中文** · [English](README.en.md)

<p align="left">
  <a href="https://markyang20040112-source.github.io/study-studio/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg" />
      <img src="assets/banner-light.svg" alt="互動學習網站生成技能與商業分析示範網站" width="100%" />
    </picture>
  </a>
</p>

<p align="left">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-badges-dark.svg" />
    <img src="assets/pipeline-badges-light.svg" alt="使用步驟：01 放入講義與板書 → 02 核對範圍與藍圖 → 03 生成互動複習網站 → 04 自動品管開箱即用" />
  </picture>
</p>

> 這是一棵從考前實戰經驗提煉出來的 **AI 互動學習網站生成技能幼苗**：把課堂講義、簡報與板書交給 AI，先對齊教學範圍與練習藍圖，再產出免安裝、打開瀏覽器就能刷題複習的專屬網站。倉庫內同時收錄第一個實戰成品「商業分析互動複習網站」，歡迎直接試用，也歡迎把你的學科經驗回饋給我們一起把它養大。

**[▶ 立即開啟線上示範網站：商業分析互動複習系統](https://markyang20040112-source.github.io/study-studio/)**（免註冊、免安裝，打開瀏覽器即可練習）

[實戰示範畫面](#showcase) · [這個技能怎麼運作](#workflow) · [成長中的幼苗與回饋進化](#roadmap) · [本機開啟與進階說明](#more)

---

<a id="showcase"></a>
## 實戰示範畫面一覽

以下是透過這套技能產出的第一個真實作品——**商業分析互動複習網站**的實際畫面：

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/showcase/01-concept-explorer.png" alt="觀念探索互動實驗器與動態尺規" width="100%" />
      <br />
      <strong>觀念互動探索實驗器</strong>：先用拖動實驗器與動態視覺尺規看懂公式原理，再進階做題，不靠死記硬背。
    </td>
    <td width="50%" valign="top">
      <img src="assets/showcase/02-practice-dynamic.png" alt="Given Data 獨立卡片與動態換數手算練習" width="100%" />
      <br />
      <strong>動態換數手算練習</strong>：把題目已知條件整理成獨立卡片，點擊「換一組數字」就能重新生成題目數據防死背。
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/showcase/03-quick-cram.png" alt="考前衝刺救急包錯題整理彈窗" width="100%" />
      <br />
      <strong>考前衝刺救急包</strong>：自動彙整所有答錯或看過提示的弱點題目，考前打開一頁複習核心口訣與必背公式。
    </td>
    <td width="50%" valign="top">
      <img src="assets/showcase/04-mastery-dashboard.png" alt="學習戰力分析儀表板與三色掌握度進度條" width="100%" />
      <br />
      <strong>三色掌握度與戰力分析</strong>：即時統計「已精通 / 需加強 / 未作答」分佈，所有進度自動存在瀏覽器並支援匯出備份。
    </td>
  </tr>
</table>

---

<a id="workflow"></a>
## 這個技能怎麼把講義變成互動學習網站？

* **嚴守課堂板書與考試範圍**：AI 吸收投影片與筆記時會先比對授課定義，主動排除超綱內容與衝突寫法，不讓複習網站教錯重點。
* **先確認藍圖，再開始製作網站**：不會一拿到教材就盲目動手，而是先和你對齊單元順序、題型難度階梯與互動元件構想，確認後才產出網站。
* **從觀念理解到動態換數防死背**：網站拆成「觀念探索 → 觀念選擇 → 手算快打 → 綜合實戰 → 魔王應用」階梯節奏，並提供隨機換數與錯題盲點回饋，確保每次練習都是真懂。
* **交付前自動完成品質檢查**：產出的網站完全不需要複雜的後端環境或註冊登入，並會在交付前自動檢查數學公式排版、數值輸入容錯與隨機題目穩定度。

---

<a id="roadmap"></a>
## 成長中的幼苗：三大進化與回饋機制

這個倉庫最初是為了趕在考前快速複習而實作，再請 AI 整理出初版經驗技能——它還是一棵持續成長的「幼苗」，非常需要跨學科的實戰回饋來一起打磨得更成熟：

* **開放三種 GitHub 回饋通道**：無論是教學流程建議、排版異常回報，還是你把這套技能套用到其他科目或自己魔改出的好設計，都歡迎直接到 [**Issues**](https://github.com/markyang20040112-source/study-studio/issues) 分享給我們。
* **定期自動檢查與無損更新**：技能內建每季定期檢查更新機制，在徵詢同意後進行無損升級，更新前會自動備份本機修改，且絕不會覆蓋你自己的講義或已產出的網站。
* **作業不打斷的自動優化系統**：在實際使用技能製作網站的過程中，發現任何痛點都能先靜默暫存於清單中不打斷作業；等網站完成交付後，再決定要升級本機技能或一鍵回報回上游倉庫。

---

<a id="more"></a>
<details>
<summary>想在本機開啟示範網站、啟用這套 AI 技能，或查看資料夾與指令說明？</summary>

### 1. 本機開啟示範網站

```bash
git clone https://github.com/markyang20040112-source/study-studio.git
cd study-studio
```

下載後直接以瀏覽器打開以下檔案即可離線練習，不需安裝任何額外軟體：

```text
generated_studios/20261106_商業分析計算題複習系統/02_web_studio/index.html
```

### 2. 啟用 AI 學習網站生成技能

將本倉庫克隆至工作區後，AI 代理程式會自動讀取 `.agents/skills/eduweb-generator/SKILL.md` 進入流程；你只需要提供自己的課程講義、簡報或筆記並說：「我想做一個這門課的互動複習網站」，就會先引導核對範圍與藍圖，再產出歸檔於 `generated_studios/` 的專屬網站。

### 3. 檢查技能更新與回報優化經驗

```bash
# 檢查上游是否有新版本（預設每季檢查一次，--force 可立即檢查；--apply 經備份後無損更新）
python .agents/skills/eduweb-generator/scripts/check_skill_updates.py --check-only --force

# 將暫存靈感或回饋直接送往 GitHub Issues（支援 gh CLI、匿名 Webhook 與預填網址三通道）
python .agents/skills/eduweb-generator/scripts/report_skill_feedback.py --file generated_studios/_pending_skill_inspirations.md --category FR-FLOW
```

> 若想啟用免登入 GitHub 的匿名 Webhook 通道，可參考 `.agents/skills/eduweb-generator/scripts/apps_script_webhook_template.gs` 部署自己的轉發端點，並將網址填入 `.agents/skills/eduweb-generator/config/skill_config.json`。

### 4. 倉庫目錄概覽與自動化驗證

```text
study-studio/
├── .agents/skills/eduweb-generator/    # AI 學習網站生成技能核心（規範、模板、更新與回報腳本、品質檢查）
├── .github/                            # Issue 表單範本、示範網站 Pages 部署與品質 CI 工作流
├── assets/                             # 門面橫幅、流程徽章、作品集封面與實戰畫面截圖
├── generated_studios/                  # 已生成之互動學習網站與規劃藍圖歸檔
├── README.md / README.en.md            # 中英雙語專案說明
└── LICENSE                             # MIT License
```

```bash
# 執行生成技能品質驗證套件
python .agents/skills/eduweb-generator/verification_harness/run_harness.py
```

</details>
