#!/bin/bash
# macOS 双击启动脚本

# 获取脚本所在目录
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# 切换到项目目录
cd "$DIR"

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    osascript -e 'display dialog "Python 3 未安装。请先安装 Python 3。" buttons {"确定"} default button "OK"'
    exit 1
fi

# 检查是否在虚拟环境中
if [[ "$VIRTUAL_ENV" == "" ]]; then
    # 尝试创建并激活虚拟环境
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi

    # 激活虚拟环境
    source venv/bin/activate

    # 安装依赖
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
    fi
fi

# 运行程序
python3 run.py

# 保持终端窗口打开
read -p "按 Enter 键退出..."