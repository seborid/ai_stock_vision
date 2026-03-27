#!/usr/bin/env python
"""
模块导入测试脚本
验证所有模块都可以正确导入
"""
import sys

def test_imports():
    """测试所有模块的导入"""
    print("=" * 50)
    print("开始测试模块导入...")
    print("=" * 50)

    # 测试constants
    try:
        from constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT, FONTS
        print("✓ constants.py 导入成功")
    except Exception as e:
        print(f"✗ constants.py 导入失败: {e}")
        return False

    # 测试styles
    try:
        from styles import setup_styles
        print("✓ styles.py 导入成功")
    except Exception as e:
        print(f"✗ styles.py 导入失败: {e}")
        return False

    # 测试chart_manager
    try:
        from chart_manager import ChartManager
        print("✓ chart_manager.py 导入成功")
    except Exception as e:
        print(f"✗ chart_manager.py 导入失败: {e}")
        return False

    # 测试quick_list
    try:
        from quick_list import QuickListManager
        print("✓ quick_list.py 导入成功")
    except Exception as e:
        print(f"✗ quick_list.py 导入失败: {e}")
        return False

    # 测试stock_viewer
    try:
        from stock_viewer import StockViewer
        print("✓ stock_viewer.py 导入成功")
    except Exception as e:
        print(f"✗ stock_viewer.py 导入失败: {e}")
        return False

    # 测试包导入（可选，需要包在Python路径中）
    try:
        # 将当前目录添加到路径
        import os
        sys.path.insert(0, os.path.dirname(__file__))
        from bdv import StockViewer as StockViewer2
        print("✓ 包导入成功 (bdv.StockViewer)")
    except Exception as e:
        print(f"⚠ 包导入跳过: {e} (这是正常的，不影响功能)")

    print("=" * 50)
    print("所有模块导入测试通过！")
    print("=" * 50)
    return True

if __name__ == '__main__':
    success = test_imports()
    sys.exit(0 if success else 1)
