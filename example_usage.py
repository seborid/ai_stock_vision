#!/usr/bin/env python
"""
Stock Viewer 使用示例
展示如何使用重构后的模块
"""

# 示例 1: 使用主程序
def example_1():
    """最简单的使用方式"""
    from stock_viewer import StockViewer
    import tkinter as tk

    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()


# 示例 2: 使用单独的模块
def example_2():
    """使用ChartManager创建独立的图表"""
    from chart_manager import ChartManager
    import tkinter as tk

    root = tk.Tk()
    frame = tk.Frame(root)
    frame.pack()

    # 创建图表管理器
    chart_mgr = ChartManager(frame)

    # 添加测试数据
    test_data = [
        {'date': '2026-03-20', 'close': 100, 'open': 95, 'high': 105, 'low': 90},
        {'date': '2026-03-21', 'close': 102, 'open': 100, 'high': 103, 'low': 98},
        {'date': '2026-03-22', 'close': 98, 'open': 102, 'high': 102, 'low': 95},
        {'date': '2026-03-23', 'close': 105, 'open': 98, 'high': 106, 'low': 97},
        {'date': '2026-03-24', 'close': 103, 'open': 105, 'high': 107, 'low': 100},
    ]

    chart_mgr.update_chart(test_data)
    root.mainloop()


# 示例 3: 使用QuickListManager
def example_3():
    """使用QuickListManager管理股票列表"""
    from quick_list import QuickListManager
    from stock_api import StockDataAPI
    import tkinter as tk

    root = tk.Tk()
    listbox = tk.Listbox(root)
    listbox.pack()

    # 创建快速列表管理器
    api = StockDataAPI()
    quick_mgr = QuickListManager(listbox, api, 'test_quick_list.json')

    # 添加股票
    quick_mgr.add_stock('600519', '贵州茅台')
    quick_mgr.add_stock('000001', '平安银行')

    # 设置回调
    def on_stock_selected(stock_code):
        print(f"选中股票: {stock_code}")

    quick_mgr.set_stock_selected_callback(on_stock_selected)

    root.mainloop()


# 示例 4: 使用样式
def example_4():
    """应用自定义样式"""
    from styles import setup_styles
    import tkinter.ttk as ttk
    import tkinter as tk

    root = tk.Tk()

    # 设置样式
    setup_styles()

    # 应用样式
    frame = ttk.Frame(root, style='Card.TFrame')
    frame.pack(padx=20, pady=20)

    label = ttk.Label(frame, text="Hello, Stock Viewer!", style='Title.TLabel')
    label.pack()

    root.mainloop()


# 示例 5: 使用常量
def example_5():
    """使用颜色和字体常量"""
    from constants import COLORS, FONTS
    import tkinter as tk

    root = tk.Tk()

    # 使用常量创建标签
    label = tk.Label(
        root,
        text="使用常量的标签",
        bg=COLORS['bg_primary'],
        fg=COLORS['text_primary'],
        font=FONTS['h1']
    )
    label.pack(padx=20, pady=20)

    root.mainloop()


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        examples = {
            '1': example_1,
            '2': example_2,
            '3': example_3,
            '4': example_4,
            '5': example_5,
        }

        if example_num in examples:
            print(f"运行示例 {example_num}...")
            examples[example_num]()
        else:
            print(f"未知示例: {example_num}")
            print("可用示例: 1, 2, 3, 4, 5")
    else:
        print("使用方法: python example_usage.py <示例编号>")
        print("\n可用示例:")
        print("  1 - 使用主程序")
        print("  2 - 使用ChartManager创建独立图表")
        print("  3 - 使用QuickListManager管理列表")
        print("  4 - 应用自定义样式")
        print("  5 - 使用颜色和字体常量")
