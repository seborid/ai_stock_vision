#!/usr/bin/env python
"""
代码统计工具
统计项目中所有Python文件的详细行数信息
"""
import os
from pathlib import Path
from typing import Dict, List, Tuple

def count_file_lines(filepath: str) -> Tuple[int, int, int, int]:
    """
    统计文件行数
    返回: (总行数, 代码行数, 空行数, 注释行数)
    """
    total = 0
    code = 0
    blank = 0
    comments = 0
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        total = len(lines)
        in_docstring = False
        
        for line in lines:
            stripped = line.strip()
            
            # 检查是否在文档字符串中
            if '"""' in line or "'''" in line:
                in_docstring = not in_docstring
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    if stripped.count('"""') >= 2 or stripped.count("'''") >= 2:
                        # 单行文档字符串
                        if stripped.startswith('"""') or stripped.startswith("'''"):
                            comments += 1
                        in_docstring = False
                    else:
                        comments += 1
                continue
            
            # 如果在文档字符串中，算作注释
            if in_docstring:
                comments += 1
                continue
            
            # 空行
            if not stripped:
                blank += 1
            # 注释行
            elif stripped.startswith('#'):
                comments += 1
            # 代码行
            else:
                code += 1
                
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
    
    return total, code, blank, comments


def format_number(num: int) -> str:
    """格式化数字，添加千位分隔符"""
    return f"{num:,}"


def main():
    """主函数"""
    # 忽略的目录
    ignore_dirs = {'.claude', '__pycache__', '.git', 'venv', 'env', '.pytest_cache'}
    
    # 只统计 .py 文件
    py_files = []
    
    for root, dirs, files in os.walk('.'):
        # 移除忽略的目录
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                py_files.append(filepath)
    
    if not py_files:
        print("未找到Python文件")
        return
    
    # 统计每个文件
    file_stats = {}
    total_total = 0
    total_code = 0
    total_blank = 0
    total_comments = 0
    
    for filepath in sorted(py_files):
        total, code, blank, comments = count_file_lines(filepath)
        file_stats[filepath] = {
            'total': total,
            'code': code,
            'blank': blank,
            'comments': comments
        }
        total_total += total
        total_code += code
        total_blank += blank
        total_comments += comments
    
    # 打印报告
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "Stock Viewer 代码统计报告" + " " * 32 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    # 文件列表
    print("📁 文件统计")
    print("┌" + "─" * 76 + "┐")
    print("│ 文件名" + " " * 42 + "总行  代码  空行  注释 │")
    print("├" + "─" * 76 + "┤")
    
    for filepath, stats in sorted(file_stats.items(), key=lambda x: x[1]['total'], reverse=True):
        filename = filepath.lstrip('./')
        total = format_number(stats['total'])
        code = format_number(stats['code'])
        blank = format_number(stats['blank'])
        comments = format_number(stats['comments'])
        
        print(f"│ {filename:<50} {total:>5} {code:>5} {blank:>5} {comments:>5} │")
    
    print("├" + "─" * 76 + "┤")
    print(f"│ {'总计':<50} {format_number(total_total):>5} {format_number(total_code):>5} {format_number(total_blank):>5} {format_number(total_comments):>5} │")
    print("└" + "─" * 76 + "┘")
    print()
    
    # 统计摘要
    print("📊 统计摘要")
    print("┏" + "━" * 40 + "┓")
    print(f"┃ 文件数量:           {len(py_files):>20} ┃")
    print(f"┃ 总行数:             {format_number(total_total):>20} ┃")
    print(f"┃ 代码行数:           {format_number(total_code):>20} ┃")
    print(f"┃ 空行数:             {format_number(total_blank):>20} ┃")
    print(f"┃ 注释行数:           {format_number(total_comments):>20} ┃")
    print("┗" + "━" * 40 + "┛")
    print()
    
    # 代码质量指标
    if total_total > 0:
        code_ratio = (total_code / total_total) * 100
        comment_ratio = (total_comments / total_total) * 100
        
        print("📈 代码质量指标")
        print("┏" + "━" * 40 + "┓")
        print(f"┃ 代码占比:           {code_ratio:>18.1f}% ┃")
        print(f"┃ 注释占比:           {comment_ratio:>18.1f}% ┃")
        
        if total_code > 0:
            comment_code_ratio = (total_comments / total_code) * 100
            print(f"┃ 注释/代码比:       {comment_code_ratio:>18.1f}% ┃")
        
        print("┗" + "━" * 40 + "┛")
        print()
    
    # 模块分类
    print("📦 模块分类")
    print("┌" + "─" * 76 + "┐")
    
    modules = {
        '核心模块': ['stock_viewer.py', 'chart_manager.py', 'quick_list.py'],
        '配置模块': ['constants.py', 'styles.py'],
        '工具模块': ['stock_api.py'],
        '入口模块': ['main.py', '__init__.py'],
        '测试模块': ['test_imports.py', 'example_usage.py']
    }
    
    for category, files in modules.items():
        module_total = sum(file_stats.get(f'./{f}', {}).get('total', 0) for f in files)
        if module_total > 0:
            file_list = ', '.join(files)
            print(f"│ {category:<15} {file_list:<45} {format_number(module_total):>8} 行 │")
    
    print("└" + "─" * 76 + "┘")


if __name__ == '__main__':
    main()
