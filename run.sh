#!/bin/bash
# 法定自查制度审查工具 — 启动脚本

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Load API key
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs)
fi

if [ -z "$DEEPSEEK_API_KEY" ]; then
    echo "❌ 未配置 DEEPSEEK_API_KEY"
    echo "   编辑 .env 文件，填入你的 API Key"
    exit 1
fi

PORT=${PORT:-7860}
SHARE=""

if [ "$1" = "--share" ]; then
    SHARE="--share"
    echo "🔗 启动公网分享模式..."
else
    echo "🌐 启动本地模式: http://localhost:$PORT"
fi

python3 web_app.py $SHARE --port $PORT
