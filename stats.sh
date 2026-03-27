#!/bin/bash
# 快捷统计脚本

echo "📊 Stock Viewer 代码统计"
echo "========================================"
find . -name "*.py" -type f ! -path "./.claude/*" ! -path "./__pycache__/*" -exec wc -l {} + | sort -n
echo "========================================"
python count_lines.py
