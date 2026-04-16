#!/bin/bash
# Hermes 一键恢复脚本
# 在新机器上 clone 私有备份 repo 到 ~/.hermes-backup/，然后运行此脚本

set -e
BACKUP_DIR="$HOME/.hermes-backup"
HERMES="$HOME/.hermes"

echo "=== Hermes 配置恢复 ==="

# 1. 创建目录
mkdir -p "$HERMES"/{cron,memories,scripts,skins,workspace}

# 2. 恢复配置文件
echo "[1/6] 恢复核心配置..."
cp "$BACKUP_DIR/config.yaml" "$HERMES/" 2>/dev/null && echo "  config.yaml ✓" || echo "  config.yaml ✗"
cp "$BACKUP_DIR/.env" "$HERMES/" 2>/dev/null && echo "  .env ✓" || echo "  .env ✗"
cp "$BACKUP_DIR/auth.json" "$HERMES/" 2>/dev/null && echo "  auth.json ✓" || echo "  auth.json ✗"

# 3. 恢复 cron
echo "[2/6] 恢复定时任务..."
cp "$BACKUP_DIR/cron/jobs.json" "$HERMES/cron/" 2>/dev/null && echo "  cron/jobs.json ✓" || echo "  cron/jobs.json ✗"

# 4. 恢复 gateway 状态
echo "[3/6] 恢复 gateway 状态..."
for f in gateway_state.json channel_directory.json feishu_seen_message_ids.json skills-lock.json; do
    cp "$BACKUP_DIR/$f" "$HERMES/" 2>/dev/null && echo "  $f ✓" || true
done

# 5. 恢复脚本和 memories
echo "[4/6] 恢复脚本和 memories..."
cp -r "$BACKUP_DIR/scripts/"* "$HERMES/scripts/" 2>/dev/null || true
cp -r "$BACKUP_DIR/memories/"* "$HERMES/memories/" 2>/dev/null || true
cp -r "$BACKUP_DIR/skins/"* "$HERMES/skins/" 2>/dev/null || true

# 6. 克隆依赖仓库
echo "[5/6] 克隆依赖仓库..."
if [ ! -d "$HERMES/hermes-agent" ]; then
    git clone https://github.com/openclaw-ai/hermes-agent.git "$HERMES/hermes-agent"
    echo "  hermes-agent ✓"
else
    echo "  hermes-agent 已存在，跳过"
fi

if [ ! -d "$HERMES/workspace/crosp/l0-app" ]; then
    mkdir -p "$HERMES/workspace/crosp"
    git clone https://github.com/wyatthuangcn-rgb/crosp-l0-diagnostic.git "$HERMES/workspace/crosp/l0-app"
    ln -sf "$HERMES/workspace/crosp/l0-app/knowledge-base" "$HERMES/workspace/crosp/docs"
    echo "  C-ROSP 项目 ✓"
else
    echo "  C-ROSP 项目已存在，跳过"
fi

# 7. 安装 Python 依赖
echo "[6/6] 安装 Python 依赖..."
cd "$HERMES/hermes-agent"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt -q
    echo "  venv ✓"
else
    echo "  venv 已存在，跳过"
fi

echo ""
echo "=== 恢复完成 ==="
echo "后续步骤："
echo "  1. 检查 ~/.hermes/.env — API keys 可能需要更新"
echo "  2. 检查 ~/.hermes/auth.json — Nous token 可能需要重新认证"
echo "  3. 安装 skills: hermes skills install <name>"
echo "  4. 启动: hermes gateway run"
