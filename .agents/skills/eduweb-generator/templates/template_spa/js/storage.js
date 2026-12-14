/**
 * EduWeb Studio Template: storage.js
 * 純前端 HTML5 LocalStorage 狀態持久化管理器
 */

const STORAGE_KEY = 'EDUWEB_STUDIO_PROGRESS_V1';

const StorageManager = {
  /**
   * 載入所有進度資料
   */
  loadData() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) {
        return this.initDefault();
      }
      return JSON.parse(raw);
    } catch (e) {
      console.warn('[StorageManager] 讀取 localStorage 失敗，使用預設資料:', e);
      return this.initDefault();
    }
  },

  /**
   * 初始化預設結構
   */
  initDefault() {
    const data = {
      version: '1.0',
      lastUpdated: new Date().toISOString(),
      records: {} // { [questionId]: { status: 'unattempted'|'review_needed'|'mastered', attempts: 0, bookmarked: false, peeked: false } }
    };
    this.saveData(data);
    return data;
  },

  /**
   * 儲存進度資料
   */
  saveData(data) {
    try {
      data.lastUpdated = new Date().toISOString();
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (e) {
      console.error('[StorageManager] 儲存 localStorage 失敗:', e);
    }
  },

  /**
   * 獲取單題進度
   */
  getQuestionStatus(qid) {
    const data = this.loadData();
    return data.records[qid] || {
      status: 'unattempted',
      attempts: 0,
      bookmarked: false,
      peeked: false
    };
  },

  /**
   * 記錄作答結果
   */
  recordAnswer(qid, isCorrect, peeked = false) {
    const data = this.loadData();
    const cur = data.records[qid] || {
      status: 'unattempted',
      attempts: 0,
      bookmarked: false,
      peeked: false
    };

    cur.attempts += 1;
    if (peeked) cur.peeked = true;

    if (isCorrect) {
      // 若作答正確且未看提示，則判定為已精通；若曾看提示，維持需加強
      if (!cur.peeked) {
        cur.status = 'mastered';
      } else {
        cur.status = 'review_needed';
      }
    } else {
      cur.status = 'review_needed';
    }

    data.records[qid] = cur;
    this.saveData(data);
    return cur;
  },

  /**
   * 標記/取消星號書籤
   */
  toggleBookmark(qid) {
    const data = this.loadData();
    const cur = data.records[qid] || {
      status: 'unattempted',
      attempts: 0,
      bookmarked: false,
      peeked: false
    };
    cur.bookmarked = !cur.bookmarked;
    if (cur.bookmarked && cur.status === 'unattempted') {
      cur.status = 'review_needed';
    }
    data.records[qid] = cur;
    this.saveData(data);
    return cur.bookmarked;
  },

  /**
   * 標記已看提示
   */
  markPeeked(qid) {
    const data = this.loadData();
    const cur = data.records[qid] || {
      status: 'unattempted',
      attempts: 0,
      bookmarked: false,
      peeked: false
    };
    cur.peeked = true;
    cur.status = 'review_needed';
    data.records[qid] = cur;
    this.saveData(data);
  },

  /**
   * 計算全域掌握度統計
   */
  calculateStats(allQuestions) {
    const data = this.loadData();
    const total = allQuestions.length;
    let mastered = 0;
    let reviewNeeded = 0;
    let unattempted = 0;

    allQuestions.forEach(q => {
      const rec = data.records[q.id];
      if (!rec || rec.status === 'unattempted') {
        unattempted++;
      } else if (rec.status === 'mastered') {
        mastered++;
      } else {
        reviewNeeded++;
      }
    });

    const percentage = total > 0 ? Math.round((mastered / total) * 100) : 0;
    return { total, mastered, reviewNeeded, unattempted, percentage };
  },

  /**
   * 匯出進度為 JSON 檔案
   */
  exportProgressJSON() {
    const data = this.loadData();
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `eduweb_progress_${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  },

  /**
   * 從 JSON 字串匯入進度
   */
  importProgressJSON(jsonStr) {
    try {
      const parsed = JSON.parse(jsonStr);
      if (parsed && parsed.records) {
        this.saveData(parsed);
        return true;
      }
    } catch (e) {
      console.error('[StorageManager] 匯入 JSON 格式錯誤:', e);
    }
    return false;
  }
};

// 掛載至全域
window.StorageManager = StorageManager;
