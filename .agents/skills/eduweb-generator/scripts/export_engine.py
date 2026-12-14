#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EduWeb Studio Engine: export_engine.py
將 eduweb_engine 打包導出為獨立 ZIP 壓縮檔或複製至指定新專案資料夾
"""

import sys
import os
import shutil
import zipfile
from datetime import datetime

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

def export_zip(engine_dir, output_zip_path):
    """將引擎目錄壓縮為 ZIP"""
    print(f">>> 正在打包壓縮至: {output_zip_path} ...")
    with zipfile.ZipFile(output_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(engine_dir):
            # 排除可能存在的 .git 或臨時檔案
            if '.git' in dirs:
                dirs.remove('.git')
            if '__pycache__' in dirs:
                dirs.remove('__pycache__')

            for file in files:
                if file.endswith(('.pyc', '.pyo')):
                    continue
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, engine_dir)
                zipf.write(full_path, rel_path)
    print(f"🎉 成功打包！檔案大小: {os.path.getsize(output_zip_path) / 1024:.1f} KB")

def copy_to_target(engine_dir, target_dir):
    """將引擎目錄複製至新專案路徑"""
    print(f">>> 正在複製引擎至新目錄: {target_dir} ...")
    if os.path.exists(target_dir):
        print(f"⚠️ 目標目錄已存在: {target_dir}")
        ans = input("是否覆蓋現有內容？(y/N): ").strip().lower()
        if ans != 'y':
            print("操作已取消。")
            return
    shutil.copytree(
        engine_dir,
        target_dir,
        ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc', '*.zip'),
        dirs_exist_ok=True
    )
    print(f"🎉 成功複製至 {target_dir}！")

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    curr = script_dir
    while curr and not os.path.exists(os.path.join(curr, "generated_studios")):
        parent = os.path.dirname(curr)
        if parent == curr:
            break
        curr = parent
    engine_dir = curr

    print("=" * 60)
    print(" [EduWeb Studio Engine] 獨立導出工具")
    print("=" * 60)
    print("來源引擎目錄:", engine_dir)

    if len(sys.argv) > 1:
        target = sys.argv[1]
        if target.endswith('.zip'):
            export_zip(engine_dir, target)
        else:
            copy_to_target(engine_dir, target)
    else:
        # 預設打包至引擎內部的 dist/ 目錄，避免污染外層 Git 倉庫
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dist_dir = os.path.join(engine_dir, "dist")
        os.makedirs(dist_dir, exist_ok=True)
        zip_name = f"eduweb_engine_{timestamp}.zip"
        zip_path = os.path.join(dist_dir, zip_name)
        export_zip(engine_dir, zip_path)
        print(f"\n導出壓縮檔已存放於: {zip_path}")
        print(f"若要複製至新專案目錄，請執行: python scripts/export_engine.py <目標資料夾路徑>")

if __name__ == '__main__':
    main()
