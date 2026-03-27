import sys
import tkinter as tk
from tkinter import messagebox

# 添加当前目录到Python路径
sys.path.insert(0, '/Users/seborid/python/bdv')

from stock_viewer import StockViewer


def main():
    try:
        # 创建主窗口
        root = tk.Tk()

        # 创建应用实例
        app = StockViewer(root)

        # 启动主循环
        root.mainloop()

    except Exception as e:
        messagebox.showerror("错误", f"程序启动失败: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
