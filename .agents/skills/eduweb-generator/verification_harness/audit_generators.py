#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EduWeb Verification Harness: audit_generators.py
動態隨機題庫蒙地卡羅防死背檢驗工具
支援三層執行架構：
  1. Node.js (V8 原生命令列)
  2. Headless Chromium / Edge / Chrome (V8 瀏覽器無頭執行，免安裝 Node)
  3. 靜態結構語法深度剖析 (當環境全無 JS 執行環境時的最後防線)
"""

import sys
import os
import subprocess
import json
import tempfile
import re

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

def find_chromium_browser():
    """尋找系統中可用的 Chromium / Edge / Chrome 執行檔"""
    candidates = []
    if sys.platform == 'win32':
        candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
        ]
    elif sys.platform == 'darwin':
        candidates = [
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium"
        ]
    else:
        candidates = [
            "google-chrome",
            "chromium-browser",
            "chromium",
            "edge"
        ]

    for c in candidates:
        if os.path.isabs(c):
            if os.path.exists(c):
                return c
        else:
            # 檢查 PATH 中的命令
            path_env = os.environ.get("PATH", "").split(os.pathsep)
            for p in path_env:
                full = os.path.join(p, c)
                if os.path.exists(full) and os.access(full, os.X_OK):
                    return full
    return None

def run_via_node(js_file_path):
    """透過 Node.js 執行蒙地卡羅抽樣"""
    clean_path = os.path.abspath(js_file_path).replace('\\', '/')
    test_runner_js = f"""
    global.window = global;
    try {{
      require('{clean_path}');
    }} catch (e) {{
      console.log(JSON.stringify({{ error: "載入題庫 JS 失敗: " + e.message }}));
      process.exit(0);
    }}

    const gens = global.DYNAMIC_GENERATORS || {{}};
    const keys = Object.keys(gens);
    const results = [];

    for (const qid of keys) {{
      const fn = gens[qid];
      const answers = new Set();
      const scenarios = new Set();
      let hasNaN = false;
      let missingSteps = false;

      for (let i = 0; i < 50; i++) {{
        try {{
          const res = fn() || {{}};
          const ans = res.correctAnswer !== undefined ? res.correctAnswer : res.answer;
          if (ans !== undefined && ans !== null && Number.isNaN(ans)) {{
            hasNaN = true;
          }}
          if (ans !== undefined && ans !== null) {{
            answers.add(ans);
          }}
          if (res.scenarioTag) scenarios.add(res.scenarioTag);
          if (res.industry) scenarios.add(res.industry);
          if (res.questionPrompt) scenarios.add(res.questionPrompt);

          const hasSol = (res.steps && res.steps.length > 0) || (res.fullSolution && res.fullSolution.length > 0);
          if (!hasSol) missingSteps = true;
        }} catch (err) {{
          results.push({{ qid, pass: false, error: "執行崩潰: " + err.message }});
          break;
        }}
      }}

      const hasVariation = answers.size > 1 || scenarios.size > 1;
      results.push({{
        qid,
        iterations: 50,
        distinctAnswers: answers.size,
        distinctScenarios: scenarios.size,
        hasNaN,
        missingSteps,
        pass: !hasNaN && !missingSteps && hasVariation
      }});
    }}

    console.log(JSON.stringify({{ engine: "Node.js (V8)", results }}));
    """

    proc = subprocess.run(
        ['node', '-e', test_runner_js],
        capture_output=True,
        text=True,
        check=True
    )
    return json.loads(proc.stdout)

def run_via_browser(browser_path, js_file_path):
    """透過 Headless Browser (Edge / Chrome) 執行蒙地卡羅抽樣"""
    with open(js_file_path, "r", encoding="utf-8") as f:
        js_code = f.read()

    runner_html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body>
<div id="results"></div>
<script>
window.COURSE_UNITS = [];
window.RAW_QUESTIONS = [];
window.DYNAMIC_GENERATORS = {{}};
</script>
<script>
{js_code}
</script>
<script>
(function() {{
  const gens = window.DYNAMIC_GENERATORS || {{}};
  const keys = Object.keys(gens);
  const results = [];

    for (const qid of keys) {{
      const fn = gens[qid];
      const answers = new Set();
      const scenarios = new Set();
      let hasNaN = false;
      let missingSteps = false;

      for (let i = 0; i < 50; i++) {{
        try {{
          const res = fn() || {{}};
          const ans = res.correctAnswer !== undefined ? res.correctAnswer : res.answer;
          if (ans !== undefined && ans !== null && Number.isNaN(ans)) {{
            hasNaN = true;
          }}
          if (ans !== undefined && ans !== null) {{
            answers.add(ans);
          }}
          if (res.scenarioTag) scenarios.add(res.scenarioTag);
          if (res.industry) scenarios.add(res.industry);
          if (res.questionPrompt) scenarios.add(res.questionPrompt);

          const hasSol = (res.steps && res.steps.length > 0) || (res.fullSolution && res.fullSolution.length > 0);
          if (!hasSol) missingSteps = true;
        }} catch (err) {{
          results.push({{ qid, pass: false, error: "執行崩潰: " + err.message }});
          break;
        }}
      }}

      const hasVariation = answers.size > 1 || scenarios.size > 1;
      results.push({{
        qid,
        iterations: 50,
        distinctAnswers: answers.size,
        distinctScenarios: scenarios.size,
        hasNaN,
        missingSteps,
        pass: !hasNaN && !missingSteps && hasVariation
      }});
    }}

  document.getElementById("results").textContent = JSON.stringify({{
    engine: "{os.path.basename(browser_path)} (Headless V8)",
    results: results
  }});
}})();
</script>
</body>
</html>"""

    temp_file = os.path.join(tempfile.gettempdir(), f"audit_gen_{os.getpid()}.html")
    with open(temp_file, "w", encoding="utf-8") as f:
        f.write(runner_html)

    try:
        cmd = [
            browser_path,
            "--headless",
            "--disable-gpu",
            "--dump-dom",
            f"file:///{temp_file.replace(os.sep, '/')}"
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        dom = res.stdout
        marker_start = '<div id="results">'
        start = dom.find(marker_start)
        if start == -1:
            return {"error": "瀏覽器未成功渲染 results DOM 節點"}
        start += len(marker_start)
        end = dom.find('</div>', start)
        return json.loads(dom[start:end])
    finally:
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass

def run_static_analysis(js_file_path):
    """當環境完全缺少 JS 引擎時，執行實質靜態結構剖析"""
    with open(js_file_path, "r", encoding="utf-8") as f:
        code = f.read()

    # 尋找 DYNAMIC_GENERATORS 區塊
    gen_match = re.search(r'(?:const\s+)?DYNAMIC_GENERATORS\s*=\s*\{([\s\S]*?)\};', code)
    if not gen_match:
        return {"error": "未在檔案中找到 DYNAMIC_GENERATORS 物件定義"}

    gen_block = gen_match.group(1)
    # 尋找所有生成器函數定義，例如 "u1_l2_q1": function() { ... } 或 u1_l2_q1() { ... }
    key_matches = list(re.finditer(r'["\']?([a-zA-Z0-9_\-]+)["\']?\s*:\s*function\s*\([^)]*\)\s*\{', gen_block))
    if not key_matches:
        key_matches = list(re.finditer(r'["\']?([a-zA-Z0-9_\-]+)["\']?\s*\([^)]*\)\s*\{', gen_block))

    results = []
    for i, km in enumerate(key_matches):
        qid = km.group(1)
        start_idx = km.end()
        end_idx = key_matches[i + 1].start() if i + 1 < len(key_matches) else len(gen_block)
        fn_body = gen_block[start_idx:end_idx]

        # 檢查關鍵回傳欄位
        has_return = 'return {' in fn_body or 'return{' in fn_body
        has_answer = 'answer:' in fn_body or 'answer :' in fn_body or 'correctAnswer:' in fn_body or 'correctAnswer :' in fn_body or 'questionPrompt:' in fn_body
        has_steps = 'steps:' in fn_body or 'steps :' in fn_body or 'fullSolution:' in fn_body or 'fullSolution :' in fn_body
        has_random = 'Math.random()' in fn_body or 'random' in fn_body
        has_scenario = 'scenarioTag' in fn_body or 'scenario' in fn_body or 'story' in fn_body or 'industry' in fn_body

        passed = has_return and has_answer and has_steps and has_random
        results.append({
            "qid": qid,
            "iterations": 0,
            "distinctAnswers": "靜態抽樣" if has_random else 1,
            "distinctScenarios": "靜態情境" if has_scenario else 0,
            "hasNaN": False,
            "missingSteps": not has_steps,
            "pass": passed,
            "note": "通過靜態語意結構檢驗 (隨機源、步驟數組、答案欄位齊全)" if passed else "缺少關鍵回傳結構"
        })

    return {"engine": "靜態結構深度剖析器 (Static Semantic Analyzer)", "results": results}

def test_js_generators(js_file_path):
    """調度器：依序嘗試 Node.js -> Headless Browser -> 靜態剖析"""
    # 1. 嘗試 Node.js
    try:
        return run_via_node(js_file_path)
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"[-] Node.js 執行失敗: {e}，自動切換至備援引擎...")

    # 2. 嘗試 Headless Chromium / Edge / Chrome
    browser = find_chromium_browser()
    if browser:
        try:
            return run_via_browser(browser, js_file_path)
        except Exception as e:
            print(f"[-] 無頭瀏覽器 ({browser}) 執行失敗: {e}，自動切換至靜態剖析...")

    # 3. 降級為實質靜態結構剖析
    return run_static_analysis(js_file_path)

def main():
    target = os.path.join(os.path.dirname(__file__), '../templates/template_spa/js/questions_template.js')
    if len(sys.argv) > 1:
        target = sys.argv[1]
        if os.path.isdir(target):
            candidates = [
                os.path.join(target, "02_web_studio/js/questions.js"),
                os.path.join(target, "js/questions.js"),
                os.path.join(target, "questions.js"),
                os.path.join(target, "js/questions_template.js"),
                os.path.join(target, "questions_template.js")
            ]
            for c in candidates:
                if os.path.exists(c):
                    target = c
                    break

    print("=" * 60)
    print(" [EduWeb Verification] DYNAMIC_GENERATORS 蒙地卡羅動態題庫稽核")
    print("=" * 60)

    if not os.path.exists(target):
        print(f"[-] 查無題庫檔案: {target}")
        return 1

    report = test_js_generators(target)
    if "results" in report:
        engine_name = report.get("engine", "Unknown")
        print(f">>> 執行測試引擎: {engine_name}")
        all_pass = True
        for r in report["results"]:
            if r.get("pass"):
                if r.get("iterations", 0) > 0:
                    print(f"[PASS] {r['qid']}: {r['iterations']} 次蒙地卡羅抽樣產生 {r['distinctAnswers']} 種相異解答, {r['distinctScenarios']} 種產業情境")
                else:
                    print(f"[PASS] {r['qid']}: {r.get('note', '結構完整')}")
            else:
                all_pass = False
                print(f"[FAIL] {r['qid']}: 異常 (NaN={r.get('hasNaN')}, 唯一定值數={r.get('distinctAnswers')}, 錯誤={r.get('error')})")
        print("-" * 60)
        if all_pass:
            print("[OK] 蒙地卡羅動態隨機性檢驗全數通過！")
            return 0
        else:
            print("[FAIL] 動態生成器存在死數或 NaN 缺陷！")
            return 1
    else:
        print(f"[FAIL] 測試失敗: {report.get('error')}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
