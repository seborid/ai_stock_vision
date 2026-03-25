"""
股票行情查看器测试脚本
"""
import sys
sys.path.insert(0, '/Users/seborid/python/bdv')

from stock_api import StockDataAPI
import json


def test_stock_api():
    """测试StockDataAPI类"""
    print("=" * 50)
    print("测试 StockDataAPI 类")
    print("=" * 50)

    api = StockDataAPI()

    # 测试1: 加载示例数据
    print("\n[测试1] 加载示例数据...")
    data = api.load_example_data()
    if data:
        print("✓ 成功加载示例数据")
        print(f"  股票名称: {data.get('stock_name')}")
        print(f"  股票代码: {data.get('stock_code')}")
        print(f"  当前价格: {data.get('current_price')}")
        print(f"  涨跌幅: {data.get('change_percent')}%")
    else:
        print("✗ 加载示例数据失败")
        return False

    # 测试2: 数据验证
    print("\n[测试2] 数据验证...")
    if api.validate_stock_data(data):
        print("✓ 数据验证通过")
    else:
        print("✗ 数据验证失败")
        return False

    # 测试3: 检查历史数据
    print("\n[测试3] 检查历史数据...")
    historical_data = data.get('historical_data', [])
    if historical_data:
        print(f"✓ 找到 {len(historical_data)} 条历史数据")
        print("  前3条历史数据:")
        for i, item in enumerate(historical_data[:3], 1):
            print(f"    {i}. {item.get('date')}: 收盘价 {item.get('close')}")
    else:
        print("✗ 没有找到历史数据")
        return False

    # 测试4: 按代码查询股票
    print("\n[测试4] 按代码查询股票...")
    result = api.get_stock_by_code('600519')
    if result and result.get('stock_code') == '600519':
        print("✓ 成功查询到股票 600519")
    else:
        print("✗ 查询股票失败")
        return False

    print("\n" + "=" * 50)
    print("所有测试通过！")
    print("=" * 50)
    return True


def test_data_structure():
    """测试数据结构完整性"""
    print("\n" + "=" * 50)
    print("测试数据结构完整性")
    print("=" * 50)

    api = StockDataAPI()
    data = api.load_example_data()

    required_fields = [
        'stock_code', 'stock_name', 'current_price',
        'change_percent', 'change_amount', 'open_price',
        'prev_close', 'high_price', 'low_price',
        'volume', 'amount', 'timestamp', 'historical_data'
    ]

    print("\n检查必需字段...")
    all_present = True
    for field in required_fields:
        if field in data:
            print(f"  ✓ {field}")
        else:
            print(f"  ✗ {field} (缺失)")
            all_present = False

    if all_present:
        print("\n✓ 所有必需字段都存在")
    else:
        print("\n✗ 部分字段缺失")

    return all_present


def test_matplotlib_import():
    """测试matplotlib导入"""
    print("\n" + "=" * 50)
    print("测试 matplotlib 导入")
    print("=" * 50)

    try:
        import matplotlib
        print(f"✓ matplotlib 版本: {matplotlib.__version__}")

        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        from matplotlib.figure import Figure
        from matplotlib.patches import Rectangle
        from matplotlib.lines import Line2D
        import matplotlib.dates as mdates

        print("✓ 所有必需的 matplotlib 模块导入成功")
        return True
    except ImportError as e:
        print(f"✗ matplotlib 导入失败: {e}")
        return False


def test_tkinter_import():
    """测试tkinter导入"""
    print("\n" + "=" * 50)
    print("测试 tkinter 导入")
    print("=" * 50)

    try:
        import tkinter as tk
        from tkinter import ttk, messagebox
        print("✓ tkinter 导入成功")
        print(f"  Tk 版本: {tk.TkVersion}")
        print(f"  Tcl 版本: {tk.TclVersion}")
        return True
    except ImportError as e:
        print(f"✗ tkinter 导入失败: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "=" * 50)
    print("股票行情查看器 - 测试脚本")
    print("=" * 50)

    results = []

    # 运行所有测试
    results.append(("tkinter 导入", test_tkinter_import()))
    results.append(("matplotlib 导入", test_matplotlib_import()))
    results.append(("数据结构完整性", test_data_structure()))
    results.append(("StockDataAPI 功能", test_stock_api()))

    # 汇总结果
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)

    passed = 0
    failed = 0

    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1

    print(f"\n总计: {passed} 通过, {failed} 失败")

    if failed == 0:
        print("\n🎉 所有测试通过！应用程序可以正常使用。")
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查相关功能。")

    return failed == 0


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
