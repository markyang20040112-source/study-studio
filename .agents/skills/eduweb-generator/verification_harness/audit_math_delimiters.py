#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EduWeb Verification Harness: audit_math_delimiters.py
自動化公式定界符對稱性與 KaTeX 語法稽核工具
"""

import sys
import re
import os

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

def extract_strings_from_js(js_code):
    """
    精確提取 JS 程式碼中的字串字面值（單引號、雙引號、完整樣板字面值）
    正確處理跳脫字元、註解、巢狀樣板字面值與 ${...} 插值變數（用 X 佔位）
    """
    i = 0
    n = len(js_code)
    strings = []

    stack = ['CODE']
    expr_depths = []
    curr_str = []

    while i < n:
        ch = js_code[i]
        state = stack[-1]

        if state == 'CODE':
            if ch == '/' and i + 1 < n and js_code[i+1] == '/':
                i = js_code.find('\n', i)
                if i == -1:
                    break
            elif ch == '/' and i + 1 < n and js_code[i+1] == '*':
                end = js_code.find('*/', i + 2)
                if end == -1:
                    break
                i = end + 1
            elif ch == "'":
                stack.append('SINGLE')
                curr_str = []
            elif ch == '"':
                stack.append('DOUBLE')
                curr_str = []
            elif ch == '`':
                stack.append('TEMPLATE')
                curr_str = []

        elif state == 'SINGLE':
            if ch == '\\' and i + 1 < n:
                curr_str.append(js_code[i:i+2])
                i += 1
            elif ch == "'":
                stack.pop()
                strings.append(''.join(curr_str))
            else:
                curr_str.append(ch)

        elif state == 'DOUBLE':
            if ch == '\\' and i + 1 < n:
                curr_str.append(js_code[i:i+2])
                i += 1
            elif ch == '"':
                stack.pop()
                strings.append(''.join(curr_str))
            else:
                curr_str.append(ch)

        elif state == 'TEMPLATE':
            if ch == '\\' and i + 1 < n:
                curr_str.append(js_code[i:i+2])
                i += 1
            elif ch == '$' and i + 1 < n and js_code[i+1] == '{':
                curr_str.append('X')  # 用 X 佔位插值變數，避免 $${val}$ 變成 $$
                stack.append('EXPR')
                expr_depths.append(1)
                i += 1
            elif ch == '`':
                stack.pop()
                strings.append(''.join(curr_str))
            else:
                curr_str.append(ch)

        elif state == 'EXPR':
            if ch == '/' and i + 1 < n and js_code[i+1] == '/':
                i = js_code.find('\n', i)
                if i == -1:
                    break
            elif ch == '/' and i + 1 < n and js_code[i+1] == '*':
                end = js_code.find('*/', i + 2)
                if end == -1:
                    break
                i = end + 1
            elif ch == "'":
                j = i + 1
                while j < n:
                    if js_code[j] == '\\':
                        j += 2
                    elif js_code[j] == "'":
                        break
                    else:
                        j += 1
                i = j
            elif ch == '"':
                j = i + 1
                while j < n:
                    if js_code[j] == '\\':
                        j += 2
                    elif js_code[j] == '"':
                        break
                    else:
                        j += 1
                i = j
            elif ch == '`':
                stack.append('NESTED_TEMPLATE')
            elif ch == '{':
                expr_depths[-1] += 1
            elif ch == '}':
                expr_depths[-1] -= 1
                if expr_depths[-1] == 0:
                    expr_depths.pop()
                    stack.pop()

        elif state == 'NESTED_TEMPLATE':
            if ch == '\\' and i + 1 < n:
                i += 1
            elif ch == '`':
                stack.pop()

        i += 1

    return strings

def check_math_balance(filepath):
    """檢查指定檔案中的數學公式定界符是否平衡"""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    errors = []

    if filepath.endswith('.js'):
        # 針對 JS 檔案：只檢查字串內部的 LaTeX 定界符
        strings = extract_strings_from_js(content)
        for s in strings:
            # 排除純單一字元如 "$" (例如配置 delimiters left: '$' 或正則結尾錨點)
            if s.strip() in ['$', '$$', 'X']:
                continue

            # 排除已跳脫的 \$
            s_clean = s.replace(r'\$', '')

            # 檢查 $$ 配對
            d_count = len(re.findall(r'\$\$', s_clean))
            if d_count % 2 != 0:
                errors.append(f"JS 字串中存在未成對的 '$$' (出現 {d_count} 次): {s[:60]}...")

            # 移除 $$ 後檢查單一 $
            s_no_display = re.sub(r'\$\$[\s\S]*?\$\$', '', s_clean)
            s_count = len(re.findall(r'\$', s_no_display))
            if s_count % 2 != 0:
                errors.append(f"JS 字串中存在未成對的 '$' (出現 {s_count} 次): {s[:60]}...")

        # 檢測 JS 中未經雙重反斜線跳脫的常用 LaTeX 命令
        dangerous_escapes = re.findall(r'(?<!\\)\\(frac|begin|alpha|beta|lambda|mu|sigma|le|ge)\b', content)
        if dangerous_escapes:
            errors.append(f"在 JS 中發現未經雙重反斜線跳脫的 LaTeX 指令: {set(dangerous_escapes)} (應寫為 \\\\{dangerous_escapes[0]})")

    else:
        # Markdown 或 HTML 檔案
        clean_content = re.sub(r'```[\s\S]*?```', '', content)
        clean_content = re.sub(r'`[^`\n]+`', '', clean_content)

        d_count = len(re.findall(r'\$\$', clean_content))
        if d_count % 2 != 0:
            errors.append(f"未配對的 '$$' 區塊公式符號 (出現 {d_count} 次)")

        without_display = re.sub(r'\$\$[\s\S]*?\$\$', '', clean_content)
        s_count = len(re.findall(r'(?<!\\)\$', without_display))
        if s_count % 2 != 0:
            errors.append(f"未配對的 '$' 行內公式符號 (出現 {s_count} 次)")

    return errors

def main():
    target_files = []
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if os.path.isdir(arg):
                for root, _, files in os.walk(arg):
                    for fn in files:
                        if fn.endswith(('.js', '.html', '.md')):
                            target_files.append(os.path.join(root, fn))
            elif os.path.isfile(arg):
                target_files.append(arg)
    else:
        search_dirs = [
            os.path.join(os.path.dirname(__file__), '../templates/template_spa/js')
        ]
        for sdir in search_dirs:
            if os.path.exists(sdir):
                for root, _, files in os.walk(sdir):
                    for fn in files:
                        if fn.endswith('.js'):
                            target_files.append(os.path.join(root, fn))

    total_errors = 0
    print("=" * 60)
    print(" [EduWeb Verification] KaTeX 數學公式定界符對稱性稽核")
    print("=" * 60)

    for fp in target_files:
        if not os.path.isfile(fp):
            continue
        errs = check_math_balance(fp)
        rel_fp = os.path.relpath(fp)
        if errs:
            print(f"[FAIL] {rel_fp}")
            for e in errs:
                print(f"       [-] {e}")
            total_errors += len(errs)
        else:
            print(f"[PASS] {rel_fp}")

    print("-" * 60)
    if total_errors == 0:
        print("[OK] 稽核通過：所有數學公式定界符完全對稱且無危險跳脫！")
        return 0
    else:
        print(f"[FAIL] 稽核失敗：發現 {total_errors} 處定界符或跳脫異常！")
        return 1

if __name__ == '__main__':
    sys.exit(main())
