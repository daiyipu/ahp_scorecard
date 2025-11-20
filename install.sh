#!/bin/bash

# 层次综合模糊法评分卡系统 - Linux/macOS安装脚本

set -e  # 遇到错误立即退出

echo "=================================================="
echo "   层次综合模糊法评分卡系统 - 安装程序"
echo "=================================================="
echo ""

# 检查系统类型
OS_TYPE=$(uname -s)
echo "检测到系统: $OS_TYPE"

# 检查Python环境
echo "检查Python环境..."

if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python 3.8或更高版本"
    echo "下载地址: https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
echo "✓ Python版本: $PYTHON_VERSION"

# 检查Python版本是否满足要求
python3 -c "import sys; exit(0) if sys.version_info >= (3, 8) else exit(1)" && \
    echo "✓ Python版本符合要求(>=3.8)" || {
    echo "错误: Python版本需要3.8或更高"
    exit 1
}

# 检查pip是否可用
if ! command -v pip3 &> /dev/null; then
    echo "错误: 未找到pip3，请先安装pip"
    exit 1
fi

echo "✓ pip3可用"

# 创建虚拟环境（可选）
read -p "是否创建Python虚拟环境？(推荐) [y/N]: " create_venv
if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo "创建虚拟环境..."
    python3 -m venv ahp_venv
    source ahp_venv/bin/activate
    echo "✓ 虚拟环境已创建并激活"
fi

# 安装依赖
echo ""
echo "安装项目依赖..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ 依赖安装完成"
else
    echo "✗ 依赖安装失败"
    exit 1
fi

# 设置执行权限
chmod +x run_app.py

echo ""
echo "=================================================="
echo "           安装完成！"
echo "=================================================="
echo ""
echo "启动系统方式:"
echo "1. 使用启动脚本: python3 run_app.py"
echo "2. 直接启动: streamlit run streamlit_app.py"
echo ""
echo "系统将在浏览器中打开: http://localhost:8501"
echo ""
echo "快速启动命令:"
echo "  python3 run_app.py"
echo ""
echo "如需帮助，请查看 README.md 文件"
echo "=================================================="