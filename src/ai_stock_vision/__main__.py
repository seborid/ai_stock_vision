import sys
import tkinter as tk
from src.ai_stock_vision.gui.stock_viewer import StockViewer
def main():
    sys.path.insert(0, './')
    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()

if __name__ == '__main__':
    main()