#!/bin/bash
# C-ROSP 自动备份脚本
# 提交所有变更并推送到 GitHub
# 由于 git push 在本机很慢(120s+)，用后台执行

cd /home/openclaw/.hermes/workspace/crosp/l0-app

# 从 gitignored 文件读取 token
TOKEN_FILE="$(dirname "$0")/.backup-token"
TOKEN=$(cat "$TOKEN_FILE" 2>/dev/null | tr -d '\n')
if [ -n "$TOKEN" ]; then
    git remote set-url origin "https://wyatthuangcn-rgb:${TOKEN}@github.com/wyatthuangcn-rgb/crosp-l0-diagnostic.git" 2>/dev/null
fi

# 检查是否有变更
if git diff --quiet && git diff --cached --quiet && [ -z "$(git ls-files --others --exclude-standard)" ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') - No changes, skipping backup"
    exit 0
fi

# 添加所有变更（排除凭据文件）
git add -A
git reset HEAD knowledge-base/运维/凭据.md 2>/dev/null

# 提交
TIMESTAMP=$(date '+%Y-%m-%d %H:%M')
git commit -m "auto backup: $TIMESTAMP" --quiet

# 后台推送（本机 push 很慢）
nohup git push origin main --quiet > /tmp/crosp-backup-push.log 2>&1 &

echo "$(date '+%Y-%m-%d %H:%M:%S') - Backup committed, push running in background (PID: $!)"
