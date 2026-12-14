#!/usr/bin/env bash
# ==============================================================================
# EduWeb Studio Engine: init_new_repo.sh (Bash)
# 獨立 Git 倉庫一鍵初始化腳本
# ==============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CURR="$SCRIPT_DIR"
while [ "$CURR" != "/" ] && [ ! -d "$CURR/generated_studios" ]; do
    CURR="$(dirname "$CURR")"
done
ENGINE_ROOT="$CURR"
REMOTE_URL="${1:-}"

echo "=========================================================="
echo " [EduWeb Studio Engine] 獨立 Git 倉庫初始化精靈 (Bash)"
echo "=========================================================="
echo "引擎根目錄: $ENGINE_ROOT"

cd "$ENGINE_ROOT"

if [ -d ".git" ]; then
    echo "⚠️ 檢測到 eduweb_engine 目錄下已存在 .git 目錄。"
    read -p "是否重新初始化此倉庫？(y/N): " confirm
    if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
        echo "已取消操作。"
        exit 0
    fi
    rm -rf .git
fi

echo ">>> 正在執行 git init ..."
git init -b main

echo ">>> 正在暫存代碼 ..."
git add .

echo ">>> 正在建立初始提交 ..."
git commit -m "feat: initial release of EduWeb Studio Engine (pedagogical website generator framework)"

if [ -n "$REMOTE_URL" ]; then
    echo ">>> 正在添加遠端倉庫: $REMOTE_URL"
    git remote add origin "$REMOTE_URL"
    read -p "是否立即推送至 origin main？(Y/n): " do_push
    if [[ "$do_push" =~ ^[Yy]?$ ]]; then
        git push -u origin main
        echo "🎉 推送成功！新倉庫已建立並上線！"
    fi
else
    echo "✅ 本地 Git 倉庫已建立完成！"
    echo "當您在遠端建立好倉庫後，請執行："
    echo "  cd \"$ENGINE_ROOT\""
    echo "  git remote add origin <您的全新倉庫URL>"
    echo "  git push -u origin main"
fi
echo "=========================================================="
