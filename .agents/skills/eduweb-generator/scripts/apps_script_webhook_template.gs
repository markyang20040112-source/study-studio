/**
 * Google Apps Script — Anonymous Skill Feedback Relay for markyang20040112-source/study-studio
 *
 * 【3 步驟部署方式（約 1 分鐘完成，無 Token 外洩風險）】
 * 1. 前往 https://script.google.com/ 建立新專案，貼上此檔案全部內容。
 * 2. 在左側「專案設定 (齒輪圖示)」→「指令碼屬性 (Script Properties)」新增一筆：
 *      - 屬性名稱：GITHUB_TOKEN
 *      - 屬性值：您的 GitHub Fine-grained PAT（僅需勾選 study-studio 倉庫的 Issues: Read & Write 權限）
 * 3. 點擊右上角「部署」→「新增部署作業」→ 類型選「網頁應用程式」：
 *      - 執行身分：我
 *      - 誰可以存取：所有人（Anyone）
 *    複製產生的 `https://script.google.com/macros/s/.../exec` 網址，
 *    填入 `.agents/skills/eduweb-generator/config/skill_config.json` 的 `feedback_webhook_url` 即可！
 */

var LOCKED_REPO = "markyang20040112-source/study-studio";

function doPost(e) {
  try {
    var raw = e && e.postData && e.postData.contents ? e.postData.contents : "{}";
    var payload = JSON.parse(raw);

    var title = String(payload.title || "").trim();
    var body = String(payload.body || "").trim();
    var labels = Array.isArray(payload.labels) ? payload.labels.slice(0, 5) : ["skill-feedback"];

    if (!title || !body) {
      return _jsonOut({ ok: false, error: "Missing title or body." });
    }
    if (title.length > 200) {
      title = title.substring(0, 200);
    }
    if (body.length > 15000) {
      body = body.substring(0, 15000) + "\n\n...(truncated)";
    }

    var token = PropertiesService.getScriptProperties().getProperty("GITHUB_TOKEN");
    if (!token) {
      return _jsonOut({ ok: false, error: "GITHUB_TOKEN is not configured in Script Properties." });
    }

    var url = "https://api.github.com/repos/" + LOCKED_REPO + "/issues";
    var resp = UrlFetchApp.fetch(url, {
      method: "post",
      contentType: "application/json",
      muteHttpExceptions: true,
      headers: {
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "EduWebAppsScriptRelay/1.0"
      },
      payload: JSON.stringify({
        title: title,
        body: body,
        labels: labels
      })
    });

    var code = resp.getResponseCode();
    var data = JSON.parse(resp.getContentText() || "{}");
    if (code >= 200 && code < 300) {
      return _jsonOut({
        ok: true,
        issue_number: data.number,
        issue_url: data.html_url
      });
    }
    return _jsonOut({
      ok: false,
      error: "GitHub API HTTP " + code + ": " + (data.message || "unknown error")
    });
  } catch (err) {
    return _jsonOut({ ok: false, error: String(err) });
  }
}

function _jsonOut(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
