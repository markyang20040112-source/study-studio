#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EduWeb Verification Harness: run_harness.py
一鍵執行全套品質保證驗證腳本
"""

import sys
import subprocess
import os

# 確保在 Windows 控制台環境下正確輸出 UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    scripts = [
        ("數值防禦解析測試", "test_input_parser.py"),
        ("KaTeX 公式定界符稽核", "audit_math_delimiters.py"),
        ("動態題庫隨機性檢驗", "audit_generators.py")
    ]

    print("\n" + "#" * 65)
    print("  [EduWeb Studio Engine] 啟動全套自動化驗證測試套件")
    print("#" * 65 + "\n")

    overall_pass = True
    summary = []

    target_arg = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None

    for name, script in scripts:
        script_path = os.path.join(base_dir, script)
        if not os.path.exists(script_path):
            summary.append((name, "SKIPPED (未找到腳本)"))
            continue

        print(f"\n>>> 正在執行: {name} ({script}) ...")
        cmd = [sys.executable, script_path]
        if target_arg:
            cmd.append(target_arg)
        proc = subprocess.run(cmd, cwd=base_dir)
        if proc.returncode == 0:
            summary.append((name, "PASSED [OK]"))
        else:
            summary.append((name, "FAILED [X]"))
            overall_pass = False

    print("\n" + "=" * 65)
    print("  測試套件執行摘要報告")
    print("=" * 65)
    for name, res in summary:
        print(f"  * {name.ljust(25)} : {res}")
    print("=" * 65)

    if overall_pass:
        print("\n恭喜！所有品質防呆測試全數通過，學習網站符合交付標準！\n")
        return 0
    else:
        print("\n警告：部分驗證未通過，請檢查上述錯誤訊息並修正！\n")
        return 1

if __name__ == '__main__':
    sys.exit(main())
