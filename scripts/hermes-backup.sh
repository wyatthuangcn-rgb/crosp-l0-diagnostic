#!/bin/bash
# Hermes 配置备份脚本
# 只备份不可重建的核心文件到 ~/.hermes-backup/，然后 push 到私有 GitHub repo
# 排除：代码仓库、skills、缓存、日志、会话历史

set -e
BACKUP_DIR="$HOME/.hermes-backup"
HERMES="$HOME/.hermes"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# 从 gitignored 文件读取 token
TOKEN_FILE="$HERMES/workspace/crosp/l0-app/scripts/.backup-token"
TOKEN=$(cat "$TOKEN_FILE" 2>/dev/null | tr -d '\n')
if [ -n "$TOKEN" ]; then
    cd "$BACKUP_DIR" && git remote set-url origin "https://wyatthuangcn-rgb:${TOKEN}@github.com/wyatthuangcn-rgb/hermes-backup.git" 2>/dev/null
fi

echo "[$TIMESTAMP] 开始备份 Hermes 配置..."

# 确保备份目录是 git repo
if [ ! -d "$BACKUP_DIR/.git" ]; then
    echo "错误: $BACKUP_DIR 不是 git repo，请先初始化并添加 remote"
    exit 1
fi

# 1. 核心配置
cp "$HERMES/config.yaml" "$BACKUP_DIR/" 2>/dev/null || echo "  跳过 config.yaml"
cp "$HERMES/.env" "$BACKUP_DIR/" 2>/dev/null || echo "  跳过 .env"
cp "$HERMES/auth.json" "$BACKUP_DIR/" 2>/dev/null || echo "  跳过 auth.json"

# 2. Cron 配置
mkdir -p "$BACKUP_DIR/cron"
cp "$HERMES/cron/jobs.json" "$BACKUP_DIR/cron/" 2>/dev/null || echo "  跳过 cron/jobs.json"

# 3. Gateway 状态
cp "$HERMES/gateway_state.json" "$BACKUP_DIR/" 2>/dev/null || true
cp "$HERMES/channel_directory.json" "$BACKUP_DIR/" 2>/dev/null || true
cp "$HERMES/feishu_seen_message_ids.json" "$BACKUP_DIR/" 2>/dev/null || true

# 4. Skills 锁文件（记录安装了哪些 skills，不备份 skills 本身）
cp "$HERMES/skills-lock.json" "$BACKUP_DIR/" 2>/dev/null || true

# 5. 自定义脚本
mkdir -p "$BACKUP_DIR/scripts"
cp "$HERMES/scripts/"*.sh "$BACKUP_DIR/scripts/" 2>/dev/null || true
cp "$HERMES/scripts/"*.py "$BACKUP_DIR/scripts/" 2>/dev/null || true

# 6. Memories
mkdir -p "$BACKUP_DIR/memories"
cp "$HERMES/memories/"*.md "$BACKUP_DIR/memories/" 2>/dev/null || true

# 7. Skins（自定义主题）
if [ -d "$HERMES/skins" ]; then
    mkdir -p "$BACKUP_DIR/skins"
    cp "$HERMES/skins/"*.yaml "$BACKUP_DIR/skins/" 2>/dev/null || true
fi

# 8. 恢复脚本
cp "$HERMES/workspace/crosp/l0-app/scripts/hermes-restore.sh" "$BACKUP_DIR/" 2>/dev/null || true

# Git 操作
cd "$BACKUP_DIR"
git add -A
if git diff --cached --quiet; then
    echo "[$TIMESTAMP] 无变更，跳过 commit"
else
    git commit -m "auto backup: $TIMESTAMP" --quiet
    nohup git push origin main --quiet > /tmp/hermes-backup-push.log 2>&1 &
    echo "[$TIMESTAMP] 备份完成，push 后台运行中 (PID: $!)"
fi
