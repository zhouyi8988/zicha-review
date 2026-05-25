#!/bin/bash
# 法定自查制度审查工具 — 一键安装脚本
# 用法: bash install.sh

set -e

echo "========================================"
echo "  法定自查制度审查工具 v1.0"
echo "  安装程序"
echo "========================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python3，请先安装 Python 3.10+"
    exit 1
fi
echo "✅ Python3: $(python3 --version)"

# 安装依赖
echo ""
echo "📦 正在安装依赖..."
python3 -m pip install --user python-docx PyMuPDF pyyaml requests gradio 2>&1 | tail -3

# 配置 API Key
echo ""
if [ ! -f ".env" ]; then
    read -p "请输入 DeepSeek API Key (从 platform.deepseek.com 获取): " api_key
    echo "DEEPSEEK_API_KEY=$api_key" > .env
    echo "✅ API Key 已保存"
else
    echo "✅ API Key 已配置"
fi

echo ""
echo "========================================"
echo "  安装完成！"
echo ""
echo "  启动命令："
echo "    bash run.sh         本地访问"
echo "    bash run.sh --share 生成公网链接"
echo "========================================"
