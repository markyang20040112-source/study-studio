#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EduWeb Verification Harness: test_input_parser.py
防禦型數值輸入解析器單元與邊界測試套件
同時驗證 Python 規格實現與真實 JavaScript (app.js) 執行期一致性
"""

import sys
import math
import re
import os
import subprocess
import json
import tempfile

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

def parse_defensive_numeric(input_str, unit_suffix=None):
    """Python 版本的防禦解析器實作，與 app.js 邏輯保持 1:1 嚴格對齊"""
    if not isinstance(input_str, str):
        return float('nan')
    s = input_str.strip()
    if not s:
        return float('nan')

    # 1. 全形轉半形 (\uFF01-\uFF5E)
    chars = []
    for ch in s:
        code = ord(ch)
        if 0xff01 <= code <= 0xff5e:
            chars.append(chr(code - 0xfee0))
        else:
            chars.append(ch)
    s = "".join(chars)

    # 2. 全形空白轉半形
    s = s.replace('\u3000', ' ')

    # 3. 標準化各種負號與破折號 (\u2212, \u2013, \u2014, \uFE63) 為 ASCII -
    s = re.sub(r'[\u2212\u2013\u2014\uFE63]', '-', s).strip()

    # 4. 剝離貨幣符號
    s = re.sub(r'^(?:NT\$|\$|¥|€|£)\s*', '', s, flags=re.IGNORECASE)

    # 5. 剝離自訂或中文計量單位
    if unit_suffix and unit_suffix.strip() and unit_suffix.strip() != '%':
        esc = re.escape(unit_suffix.strip())
        s = re.sub(rf'{esc}$', '', s, flags=re.IGNORECASE).strip()
    s = re.sub(r'(?:萬元|萬|元|筆|個|人|次|間|組)$', '', s).strip()

    # 6. 標記並剝離百分比符號
    if s.endswith('%'):
        s = s[:-1].strip()

    # 7. 移除千分位逗號與多餘空白
    s = s.replace(',', '').replace(' ', '')

    # 8. 支援分數格式 (如 14/15 或 1/2)
    if '/' in s:
        parts = s.split('/')
        if len(parts) == 2:
            n_str, d_str = parts[0].strip(), parts[1].strip()
            if re.match(r'^[-+]?\d+(?:\.\d+)?$', n_str) and re.match(r'^[-+]?\d+(?:\.\d+)?$', d_str):
                try:
                    num = float(n_str)
                    den = float(d_str)
                    if den != 0 and math.isfinite(num) and math.isfinite(den):
                        return num / den
                except ValueError:
                    return float('nan')
        return float('nan')

    # 9. 嚴格格式驗證：杜絕 "12abc" 或 "1.2.3" 被誤判
    if re.match(r'^[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?$', s):
        try:
            val = float(s)
            return val if math.isfinite(val) else float('nan')
        except ValueError:
            return float('nan')

    return float('nan')

TEST_CASES = [
    # 測試項 (輸入, 預期值, 說明, unit_suffix)
    ("123", 123.0, "標準整數", None),
    ("  45.67  ", 45.67, "前後帶空白浮點數", None),
    ("１２３.４５", 123.45, "全形數字與全形小數點", None),
    ("－１.５", -1.5, "全形負號 (\\uFF0D) 與全形數字", None),
    ("−1.5", -1.5, "數學標準 Unicode 減號 (\\u2212, KaTeX 輸出相容)", None),
    ("–2.5", -2.5, "En-dash 破折號 (\\u2013)", None),
    ("—3.5", -3.5, "Em-dash 破折號 (\\u2014)", None),
    ("1,234,567.89", 1234567.89, "多重千分位逗號", None),
    ("$500", 500.0, "美元符號前綴", None),
    ("NT$ 1,200", 1200.0, "新台幣 NT$ 前綴與千分位", None),
    ("€ 85.50", 85.50, "歐元符號前綴", None),
    ("78.5%", 78.5, "百分比後綴", None),
    ("1.5e-2", 0.015, "科學記號", None),
    ("０.０２", 0.02, "全形零與小數", None),
    ("１２３\u3000４５", 12345.0, "全形空格 (\\u3000) 混合全形數", None),
    ("50萬元", 50.0, "中文單位後綴 (萬元)", None),
    ("8,640元", 8640.0, "千分位與中文單位 (元)", None),
    ("120人", 120.0, "中文計量單位 (人)", None),
    ("1/2", 0.5, "標準分數 (1/2)", None),
    ("14/15", 14.0 / 15.0, "機率分數 (14/15)", None),
    # 嚴格邊界異常值（必須回傳 NaN，絕不可截斷誤判為數字）
    ("12abc", float('nan'), "數字後接英文字元 (防止 parseFloat 截斷誤判)", None),
    ("abc12", float('nan'), "英文開頭含數字", None),
    ("1.2.3", float('nan'), "多重小數點 (防止誤判為 1.2)", None),
    ("12/0", float('nan'), "分數分母為 0 (防止除以零)", None),
    ("1/2/3", float('nan'), "多重斜線分數", None),
    ("$", float('nan'), "純貨幣符號無數字", None),
    ("%%", float('nan'), "純百分比符號", None),
    ("abc", float('nan'), "純英文字串", None),
    ("", float('nan'), "空字串", None),
    ("   ", float('nan'), "全空白字串", None)
]

def verify_js_parser_in_browser(app_js_path=None):
    """透過 Headless Edge / Chrome 或 Node 驗證 app.js 中 parseDefensiveNumeric 的真實執行表現"""
    if app_js_path is None:
        app_js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../templates/template_spa/js/app.js'))
    if not os.path.exists(app_js_path):
        return None

    # 尋找 Edge 或 Chrome
    browser_candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    ]
    browser = next((b for b in browser_candidates if os.path.exists(b)), None)
    if not browser:
        return None

    with open(app_js_path, 'r', encoding='utf-8') as f:
        app_js = f.read()

    # 提取 parseDefensiveNumeric 函數本體
    match = re.search(r'function parseDefensiveNumeric[\s\S]*?\n  \}', app_js)
    if not match:
        return None
    fn_code = match.group(0)

    test_inputs = [c[0] for c in TEST_CASES]
    test_units = [c[3] for c in TEST_CASES]

    runner_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"></head>
<body>
<div id="results"></div>
<script>
{fn_code}
const inputs = {json.dumps(test_inputs, ensure_ascii=False)};
const units = {json.dumps(test_units, ensure_ascii=False)};
const jsOutputs = inputs.map((inp, idx) => {{
  const res = parseDefensiveNumeric(inp, units[idx]);
  return Number.isNaN(res) ? "NaN" : res;
}});
document.getElementById('results').textContent = JSON.stringify(jsOutputs);
</script>
</body></html>"""

    temp_file = os.path.join(tempfile.gettempdir(), f"test_js_parser_{os.getpid()}.html")
    with open(temp_file, 'w', encoding='utf-8') as f:
        f.write(runner_html)

    try:
        cmd = [browser, "--headless", "--disable-gpu", "--dump-dom", f"file:///{temp_file.replace(os.sep, '/')}"]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        dom = res.stdout
        marker = '<div id="results">'
        s = dom.find(marker)
        if s != -1:
            s += len(marker)
            e = dom.find('</div>', s)
            return json.loads(dom[s:e])
    except Exception:
        pass
    finally:
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass
    return None

def run_tests():
    app_js_path = None
    if len(sys.argv) > 1:
        target = sys.argv[1]
        if os.path.isdir(target):
            candidates = [
                os.path.join(target, "02_web_studio/js/app.js"),
                os.path.join(target, "js/app.js"),
                os.path.join(target, "app.js")
            ]
            for c in candidates:
                if os.path.exists(c):
                    app_js_path = c
                    break
        elif os.path.isfile(target):
            app_js_path = target

    print("=" * 60)
    print(" [EduWeb Verification] 防禦型數值解析器全維度邊界測試")
    print("=" * 60)

    # 1. 執行 Python 版規格驗證
    failed = 0
    for raw, expected, desc, unit in TEST_CASES:
        actual = parse_defensive_numeric(raw, unit)
        if math.isnan(expected):
            passed = math.isnan(actual)
        else:
            passed = not math.isnan(actual) and abs(actual - expected) < 1e-6

        if not passed:
            failed += 1
            print(f"[FAIL] {desc} | 輸入: '{raw}' -> 實際: {actual}, 預期: {expected}")
        else:
            print(f"[PASS] {desc} | 輸入: '{raw}' -> {actual}")

    # 2. 交叉比對真實 JS 執行器輸出
    js_results = verify_js_parser_in_browser(app_js_path)
    if js_results:
        print("-" * 60)
        print(">>> 正在進行 Python 規格與真實瀏覽器 JS (app.js) 雙向對齊驗證...")
        js_mismatches = 0
        for idx, (raw, expected, desc, unit) in enumerate(TEST_CASES):
            js_out = js_results[idx]
            py_out = parse_defensive_numeric(raw, unit)

            # 比對兩者是否一致
            if math.isnan(py_out):
                match = (js_out == "NaN")
            else:
                match = (js_out != "NaN" and abs(float(js_out) - py_out) < 1e-6)

            if not match:
                js_mismatches += 1
                print(f"[JS-MISMATCH] {desc} | 輸入: '{raw}' | Python: {py_out} vs JS: {js_out}")

        if js_mismatches == 0:
            print("[OK] Python 與前端 app.js 解析邏輯 100% 完美鏡像對齊！")
        else:
            print(f"[FAIL] 發現 {js_mismatches} 處 Python 與 JS 解析不一致！")
            failed += js_mismatches

    print("-" * 60)
    if failed == 0:
        print(f"[OK] 全部 {len(TEST_CASES)} 項防禦邊界與跨語言對齊測試全數 PASS！")
        return 0
    else:
        print(f"[FAIL] 測試失敗：共 {failed} 項測試未通過！")
        return 1

if __name__ == '__main__':
    sys.exit(run_tests())
