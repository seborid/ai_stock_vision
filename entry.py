import sys
import os

# 将 src 目录加入路径
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from ai_stock_vision.gui.stock_viewer import StockViewer
import tkinter as tk

if __name__ == '__main__':
    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()
