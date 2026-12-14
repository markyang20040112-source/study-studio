/**
 * EduWeb Studio Template: app.js
 * 應用程式狀態機、DOM 渲染控制器、作答防禦解析與互動事件
 */

(function () {
  'use strict';

  // 全域狀態機
  const AppState = {
    currentUnit: 1,
    currentLevel: 1,
    activeMode: 'standard', // 'standard' | 'weakness' | 'cram'
    dynamicInstances: {},   // 緩存當前題目動態變形實例 { [qid]: generatorResult }
    shuffledOptions: {}     // 緩存當前選擇題洗牌後的選項順序
  };

  /**
   * 防禦型數值解析器：
   * 1. 全形轉半形 (\uFF01-\uFF5E)
   * 2. 全形空白 (\u3000) 轉半形
   * 3. Unicode 負號/破折號 (\u2212, \u2013, \u2014, \uFE63) 轉 ASCII -
   * 4. 剝離千分位逗號與多餘空白
   * 5. 剝離貨幣符號 ($, NT$, ￥, €)
   * 6. 剝離中文計量單位 (萬元, 萬, 元, 筆, 個, 人, 次, 間, 組) 及題目自訂 unitSuffix
   * 7. 支援分數格式 (例如 14/15 或 1/2)
   * 8. 嚴格格式驗證：防止 "12abc" 或 "1.2.3" 被 parseFloat 靜默截斷
   */
  function parseDefensiveNumeric(inputStr, unitSuffix) {
    if (typeof inputStr !== 'string') return NaN;
    let s = inputStr.trim();
    if (!s) return NaN;

    // 1. 全形轉半形
    s = s.replace(/[\uFF01-\uFF5E]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0xfee0));

    // 2. 全形空白轉半形
    s = s.replace(/\u3000/g, ' ');

    // 3. 標準化各種負號與破折號為 ASCII -
    s = s.replace(/[\u2212\u2013\u2014\uFE63]/g, '-');

    // 4. 去除多餘空白
    s = s.trim();

    // 5. 剝離貨幣符號 ($, NT$, ￥, €)
    s = s.replace(/^(?:NT\$|\$|¥|€|£)\s*/i, '');

    // 6. 剝離自訂或中文計量單位
    if (unitSuffix && unitSuffix.trim() && unitSuffix.trim() !== '%') {
      const esc = unitSuffix.trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      s = s.replace(new RegExp(esc + '$', 'i'), '').trim();
    }
    s = s.replace(/(?:萬元|萬|元|筆|個|人|次|間|組)$/, '').trim();

    // 7. 若結尾為百分比，剝離 %
    if (s.endsWith('%')) {
      s = s.slice(0, -1).trim();
    }

    // 8. 移除千分位逗號與連續空白
    s = s.replace(/,/g, '').replace(/\s+/g, '');

    // 9. 支援分數格式 (如 14/15 或 1/2)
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

    // 10. 嚴格比對合法浮點數或科學記號格式（防止 "12abc" 或 "1.2.3" 被誤判）
    if (/^[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?$/.test(s)) {
      const val = Number(s);
      return isFinite(val) ? val : NaN;
    }

    return NaN;
  }

  /**
   * Fisher-Yates 選項洗牌器 (維持純陣列副本)
   */
  function shuffleArray(arr) {
    const copy = [...arr];
    for (let i = copy.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  /**
   * 安全調用 KaTeX 渲染 (具備非同步載入重試機制)
   */
  function renderMath(container) {
    if (!container) return;
    if (window.renderMathInElement) {
      try {
        window.renderMathInElement(container, {
          delimiters: [
            { left: '$$', right: '$$', display: true },
            { left: '$', right: '$', display: false }
          ],
          throwOnError: false,
          errorColor: '#ef4444'
        });
      } catch (err) {
        console.warn('[KaTeX Render Warning]', err);
      }
    } else {
      setTimeout(() => {
        if (window.renderMathInElement && container) {
          try {
            window.renderMathInElement(container, {
              delimiters: [
                { left: '$$', right: '$$', display: true },
                { left: '$', right: '$', display: false }
              ],
              throwOnError: false,
              errorColor: '#ef4444'
            });
          } catch (e) {}
        }
      }, 300);
    }
  }

  /**
   * 更新全域掌握度儀表板
   */
  function updateDashboard() {
    const stats = StorageManager.calculateStats(window.RAW_QUESTIONS || []);
    
    // 更新數值文字
    const elMastered = document.getElementById('statMasteredCount');
    const elReview = document.getElementById('statReviewCount');
    const elTotal = document.getElementById('statTotalCount');
    const elPct = document.getElementById('globalPercentageText');
    const elRing = document.getElementById('globalProgressRing');

    if (elMastered) elMastered.textContent = stats.mastered;
    if (elReview) elReview.textContent = stats.reviewNeeded;
    if (elTotal) elTotal.textContent = stats.total;
    if (elPct) elPct.textContent = `${stats.percentage}%`;

    if (elRing) {
      const circumference = 201; // 2 * PI * 32
      const offset = circumference - (stats.percentage / 100) * circumference;
      elRing.style.strokeDashoffset = offset;
    }
  }

  /**
   * 渲染左側單元導覽清單
   */
  function renderUnitNav() {
    const nav = document.getElementById('unitNav');
    if (!nav || !window.COURSE_UNITS) return;

    nav.innerHTML = '';
    window.COURSE_UNITS.forEach(u => {
      const btn = document.createElement('button');
      btn.className = `unit-btn ${u.id === AppState.currentUnit ? 'active' : ''}`;
      btn.innerHTML = `<span>${u.name}</span>`;
      btn.addEventListener('click', () => {
        AppState.currentUnit = u.id;
        AppState.activeMode = 'standard';
        renderUnitNav();
        renderMainView();
      });
      nav.appendChild(btn);
    });
  }

  /**
   * 渲染頂部 Level 標籤
   */
  function setupLevelTabs() {
    const tabs = document.querySelectorAll('.level-tab');
    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        tabs.forEach(t => {
          t.classList.remove('active');
          t.setAttribute('aria-selected', 'false');
        });
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');
        AppState.currentLevel = parseInt(tab.dataset.level, 10);
        AppState.activeMode = 'standard';
        renderMainView();
      });
    });
  }

  /**
   * 渲染主畫面內容（依據 activeMode 與 currentLevel）
   */
  function renderMainView() {
    const viewport = document.getElementById('contentViewport');
    if (!viewport) return;

    if (AppState.activeMode === 'cram') {
      renderCramView(viewport);
      return;
    }

    if (AppState.currentLevel === 0) {
      renderLevel0Explore(viewport);
      return;
    }

    renderQuestionList(viewport);
  }

  /**
   * Level 0 觀念探索微元件展示區
   */
  function renderLevel0Explore(container) {
    container.innerHTML = `
      <div class="question-card">
        <div class="question-header">
          <span class="badge-level">Level 0 觀念探索</span>
          <h3>SMC vs Jaccard 雙 0 稀疏矩陣互動實驗器</h3>
        </div>
        <p>滑動下方滑桿，動態增加兩名會員皆「未購買」的商品項目數 $d$。觀察分子分母皆含 $d$ 的 SMC 與剔除 $d$ 的 Jaccard 變化：</p>
        
        <div class="control-row" style="margin: 1.5rem 0;">
          <label for="dSlider">雙 0 項目數 \(d\)：<strong id="dValText">50</strong> 項</label>
          <input type="range" id="dSlider" min="0" max="1000" step="10" value="50" class="slider-full">
        </div>

        <div class="given-data-grid" style="margin-bottom: 1.5rem;">
          <div class="data-cell"><span class="label">共同購買 a</span><span class="value">10</span></div>
          <div class="data-cell"><span class="label">僅甲買 b</span><span class="value">5</span></div>
          <div class="data-cell"><span class="label">僅乙買 c</span><span class="value">5</span></div>
          <div class="data-cell"><span class="label">皆未買 d</span><span class="value" id="dispD">50</span></div>
        </div>

        <div class="given-data-grid">
          <div class="data-cell" style="background: #eef2ff;">
            <span class="label">SMC 相似度 (含 d)</span>
            <span class="value" id="dispSMC" style="color: #4f46e5;">0.857</span>
          </div>
          <div class="data-cell" style="background: #ecfdf5;">
            <span class="label">Jaccard 相似度 (無 d)</span>
            <span class="value" id="dispJaccard" style="color: #10b981;">0.500</span>
          </div>
        </div>

        <div class="hint-container" style="margin-top: 1.5rem;">
          <div class="hint-title">💡 核心體悟</div>
          <p>當海量未買項目 $d$ 衝到 1000 時，SMC 飆升至 <strong>0.99</strong>（產生虛假的極高相似度），而 Jaccard 始終穩定在 <strong>0.50</strong>！這正是為何真實電商資料必須採用 Jaccard 的數學關鍵。</p>
        </div>
      </div>
    `;

    const slider = container.querySelector('#dSlider');
    const dispD = container.querySelector('#dispD');
    const dispSMC = container.querySelector('#dispSMC');
    const dispJaccard = container.querySelector('#dispJaccard');
    const dValText = container.querySelector('#dValText');

    if (slider) {
      slider.addEventListener('input', e => {
        const d = parseInt(e.target.value, 10);
        dValText.textContent = `${d} 項`;
        dispD.textContent = d;
        const smc = (10 + d) / (10 + 5 + 5 + d);
        const jaccard = 10 / (10 + 5 + 5);
        dispSMC.textContent = smc.toFixed(3);
        dispJaccard.textContent = jaccard.toFixed(3);
      });
    }

    renderMath(container);
  }

  /**
   * 題目清單渲染 (Level 1 ~ 4)
   */
  function renderQuestionList(container) {
    let questions = (window.RAW_QUESTIONS || []).filter(q => {
      if (AppState.activeMode === 'weakness') {
        const status = StorageManager.getQuestionStatus(q.id);
        return status.status === 'review_needed' || status.bookmarked;
      }
      return q.unit === AppState.currentUnit && q.level === AppState.currentLevel;
    });

    if (questions.length === 0) {
      container.innerHTML = `
        <div class="question-card" style="text-align: center; padding: 3rem;">
          <h3>🎉 目前查無相符題目</h3>
          <p style="color: var(--text-muted); margin-top: 0.5rem;">
            ${AppState.activeMode === 'weakness' ? '恭喜！目前沒有需加強的錯題。' : '本單元此層級目前尚未收錄題目。'}
          </p>
        </div>
      `;
      return;
    }

    container.innerHTML = '';
    questions.forEach(q => {
      const card = createQuestionCard(q);
      container.appendChild(card);
    });

    renderMath(container);
  }

  /**
   * 建立單張題目卡片 DOM
   */
  function createQuestionCard(q) {
    const card = document.createElement('div');
    card.className = 'question-card';
    card.id = `card_${q.id}`;

    const rec = StorageManager.getQuestionStatus(q.id);
    const dynamicData = AppState.dynamicInstances[q.id];

    // 取得當前題目條件 (若有動態實例則覆蓋)
    const given = dynamicData ? dynamicData.givenData : q.givenData;
    const ans = dynamicData ? dynamicData.answer : q.answer;
    const scenario = dynamicData ? dynamicData.scenarioTag : null;

    let givenDataHtml = '';
    if (given) {
      const cells = Object.keys(given).map(k => `
        <div class="data-cell">
          <span class="label">${k}</span>
          <span class="value">${typeof given[k] === 'object' ? JSON.stringify(given[k]) : given[k]}</span>
        </div>
      `).join('');

      const hasGenerator = window.DYNAMIC_GENERATORS && window.DYNAMIC_GENERATORS[q.id];

      givenDataHtml = `
        <div class="given-data-card">
          <div class="given-data-top">
            <span style="font-weight: 700; font-size: 0.85rem; color: #475569;">
              📊 Given Data ${scenario ? `(${scenario})` : ''}
            </span>
            ${hasGenerator ? `<button class="btn-shuffle" data-qid="${q.id}">🎲 換一組數字</button>` : ''}
          </div>
          <div class="given-data-grid">${cells}</div>
        </div>
      `;
    }

    let inputAreaHtml = '';
    if (q.type === 'mcq') {
      // 選擇題選項洗牌
      if (!AppState.shuffledOptions[q.id]) {
        AppState.shuffledOptions[q.id] = shuffleArray(q.options);
      }
      const opts = AppState.shuffledOptions[q.id];
      const optButtons = opts.map(opt => `
        <button class="option-btn" data-qid="${q.id}" data-optid="${opt.id}">
          <strong>${opt.id}.</strong> ${opt.text}
        </button>
      `).join('');

      inputAreaHtml = `<div class="options-list">${optButtons}</div>`;
    } else {
      // 手算填空題
      inputAreaHtml = `
        <div class="numeric-input-row">
          <label for="input_${q.id}">請輸入計算數值：</label>
          <input type="text" class="input-answer" id="input_${q.id}" placeholder="如 0.48">
          <button class="btn btn-primary btn-submit-answer" data-qid="${q.id}">送出檢查</button>
          <button class="btn-link btn-peek-hint" data-qid="${q.id}">💡 提示公式</button>
        </div>
        <div class="symbol-palette">
          <button class="symbol-chip" data-target="input_${q.id}" data-symbol="≤">≤</button>
          <button class="symbol-chip" data-target="input_${q.id}" data-symbol="≥">≥</button>
          <button class="symbol-chip" data-target="input_${q.id}" data-symbol="λ">λ</button>
          <button class="symbol-chip" data-target="input_${q.id}" data-symbol="μ">μ</button>
          <button class="symbol-chip" data-target="input_${q.id}" data-symbol="∞">∞</button>
        </div>
        <div class="hint-container" id="hintBox_${q.id}" style="display: none;">
          <div class="hint-title">💡 公式提示 (查看此項將標記為需加強)</div>
          <p>${q.hint || q.formula || '依教材公式推導'}</p>
        </div>
      `;
    }

    card.innerHTML = `
      <div class="question-header">
        <div style="display: flex; align-items: center; gap: 0.5rem;">
          <span class="badge-level">Level ${q.level}</span>
          <span style="font-weight: 700;">${q.title}</span>
        </div>
        <button class="btn-bookmark ${rec.bookmarked ? 'bookmarked' : ''}" data-qid="${q.id}" title="加入弱點標記">★</button>
      </div>
      <p class="question-text">${q.questionText}</p>
      ${givenDataHtml}
      ${inputAreaHtml}
    `;

    bindCardEvents(card, q);
    return card;
  }

  /**
   * 綁定卡片點擊事件
   */
  function bindCardEvents(card, q) {
    // 星號書籤
    const btnBookmark = card.querySelector('.btn-bookmark');
    if (btnBookmark) {
      btnBookmark.addEventListener('click', () => {
        const bookmarked = StorageManager.toggleBookmark(q.id);
        btnBookmark.classList.toggle('bookmarked', bookmarked);
        updateDashboard();
      });
    }

    // 換一組數字
    const btnShuffle = card.querySelector('.btn-shuffle');
    if (btnShuffle) {
      btnShuffle.addEventListener('click', () => {
        if (window.DYNAMIC_GENERATORS && window.DYNAMIC_GENERATORS[q.id]) {
          AppState.dynamicInstances[q.id] = window.DYNAMIC_GENERATORS[q.id]();
          renderMainView();
        }
      });
    }

    // 符號晶片輸入
    const symbolChips = card.querySelectorAll('.symbol-chip');
    symbolChips.forEach(chip => {
      chip.addEventListener('click', () => {
        const targetId = chip.dataset.target;
        const sym = chip.dataset.symbol;
        const input = document.getElementById(targetId);
        if (input) {
          input.value += sym;
          input.focus();
        }
      });
    });

    // 提示公式
    const btnPeek = card.querySelector('.btn-peek-hint');
    if (btnPeek) {
      btnPeek.addEventListener('click', () => {
        const box = card.querySelector(`#hintBox_${q.id}`);
        if (box) {
          box.style.display = 'block';
          renderMath(box);
          StorageManager.markPeeked(q.id);
          updateDashboard();
        }
      });
    }

    // 選擇題選項點擊
    const optBtns = card.querySelectorAll('.option-btn');
    optBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const optId = btn.dataset.optid;
        const opt = q.options.find(o => o.id === optId);
        if (opt) {
          handleAnswerEvaluation(q, opt.isCorrect, opt.explanation);
        }
      });
    });

    // 手算填空提交
    const btnSubmit = card.querySelector('.btn-submit-answer');
    if (btnSubmit) {
      btnSubmit.addEventListener('click', () => {
        const input = card.querySelector(`#input_${q.id}`);
        const rawText = input ? input.value : '';
        const userVal = parseDefensiveNumeric(rawText, q.unitSuffix);
        if (isNaN(userVal)) {
          alert('請輸入有效數值格式！');
          return;
        }

        const dynamic = AppState.dynamicInstances[q.id];
        const targetAns = dynamic ? dynamic.answer : q.answer;
        const tol = q.tolerance !== null && q.tolerance !== undefined ? q.tolerance : 0.05;

        // 三道容錯防線：
        // 1. 第一道：精確比對與絕對容錯 (<= tol)
        let isCorrect = Math.abs(userVal - targetAns) <= tol;

        // 2. 第二道：大數相對容錯 (<= 1% 誤差，當 |targetAns| > 10 時)
        if (!isCorrect && Math.abs(targetAns) > 10) {
          const relErr = Math.abs((userVal - targetAns) / targetAns);
          if (relErr <= 0.01) isCorrect = true;
        }

        // 3. 第三道：百分比與比率小數容許轉換 (例如要求 85% 輸入 0.85 或 85 均認可)
        const hasPercent = rawText.includes('%');
        if (!isCorrect) {
          if (q.unitSuffix === '%' || (q.formula && q.formula.includes('%'))) {
            if (targetAns > 1 && Math.abs(userVal * 100 - targetAns) <= tol) isCorrect = true;
            else if (targetAns <= 1 && Math.abs(userVal / 100 - targetAns) <= tol) isCorrect = true;
          } else if (hasPercent) {
            if (Math.abs(userVal / 100 - targetAns) <= tol || Math.abs(userVal - targetAns) <= tol) isCorrect = true;
          }
        }

        handleAnswerEvaluation(q, isCorrect, null, dynamic);
      });
    }
  }

  /**
   * 作答結果判定與彈窗反饋
   */
  function handleAnswerEvaluation(q, isCorrect, distractorExpl = null, dynamicInstance = null) {
    StorageManager.recordAnswer(q.id, isCorrect);
    updateDashboard();

    const modal = document.getElementById('feedbackModal');
    const title = document.getElementById('modalTitle');
    const body = document.getElementById('modalBody');

    if (isCorrect) {
      title.textContent = '🎉 作答正確！';
      title.style.color = '#10b981';
    } else {
      title.textContent = '⚠️ 答案有誤，需要複習！';
      title.style.color = '#ef4444';
    }

    const steps = dynamicInstance ? dynamicInstance.steps : q.steps;
    const stepsHtml = steps ? steps.map(s => `<li>${s}</li>`).join('') : '';

    body.innerHTML = `
      ${distractorExpl ? `<div class="errata-callout"><strong>選項解析：</strong> ${distractorExpl}</div>` : ''}
      <div style="margin-top: 1rem;">
        <strong>推導步驟與解答：</strong>
        <ol style="margin-left: 1.25rem; margin-top: 0.5rem; line-height: 1.8;">
          ${stepsHtml}
        </ol>
      </div>
    `;

    renderMath(body);
    modal.style.display = 'flex';
  }

  /**
   * 考前衝刺救急包模式視圖
   */
  function renderCramView(container) {
    const questions = window.RAW_QUESTIONS || [];
    const cards = questions.map(q => `
      <div class="question-card" style="margin-bottom: 1.25rem;">
        <div class="question-header">
          <span class="badge-level">Unit ${q.unit} · Level ${q.level}</span>
          <span style="font-weight: 700;">${q.title}</span>
        </div>
        <div style="background: #f8fafc; padding: 0.75rem 1rem; border-radius: 6px; font-family: ui-monospace, monospace; margin: 0.5rem 0;">
          ${q.formula || '依板書標準定義求解'}
        </div>
        <ul style="margin-left: 1.25rem; font-size: 0.9rem; color: #334155;">
          ${(q.steps || []).slice(0, 2).map(s => `<li>${s}</li>`).join('')}
        </ul>
      </div>
    `).join('');

    container.innerHTML = `
      <div style="margin-bottom: 1.5rem;">
        <h2>⚡ 考前 30 分鐘衝刺救急包</h2>
        <p style="color: var(--text-muted);">快速瀏覽全站核心公式與速算拆解，強化短期記憶。</p>
      </div>
      ${cards}
    `;

    renderMath(container);
  }

  /**
   * 初始化入口
   */
  function init() {
    renderUnitNav();
    setupLevelTabs();
    updateDashboard();
    renderMainView();

    // 弱點清剿模式切換
    const btnWeakness = document.getElementById('btnWeaknessMode');
    if (btnWeakness) {
      btnWeakness.addEventListener('click', () => {
        AppState.activeMode = AppState.activeMode === 'weakness' ? 'standard' : 'weakness';
        btnWeakness.classList.toggle('active', AppState.activeMode === 'weakness');
        renderMainView();
      });
    }

    // 考前衝刺救急包切換
    const btnCram = document.getElementById('btnCramMode');
    if (btnCram) {
      btnCram.addEventListener('click', () => {
        AppState.activeMode = AppState.activeMode === 'cram' ? 'standard' : 'cram';
        renderMainView();
      });
    }

    // 匯出進度
    const btnExport = document.getElementById('btnExportProgress');
    if (btnExport) {
      btnExport.addEventListener('click', () => StorageManager.exportProgressJSON());
    }

    // 匯入進度
    const importInput = document.getElementById('importFile');
    if (importInput) {
      importInput.addEventListener('change', e => {
        const file = e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = ev => {
          if (StorageManager.importProgressJSON(ev.target.result)) {
            alert('進度匯入成功！');
            updateDashboard();
            renderMainView();
          } else {
            alert('進度格式有誤，無法匯入！');
          }
        };
        reader.readAsText(file);
      });
    }

    // 關閉 Modal
    const btnModalClose = document.getElementById('btnModalClose');
    const btnModalNext = document.getElementById('btnModalNext');
    const modal = document.getElementById('feedbackModal');
    if (btnModalClose && modal) {
      btnModalClose.addEventListener('click', () => modal.style.display = 'none');
    }
    if (btnModalNext && modal) {
      btnModalNext.addEventListener('click', () => modal.style.display = 'none');
    }
  }

  // DOM 準備就緒後啟動
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.App = {
    getState: () => AppState,
    renderMainView
  };
})();
