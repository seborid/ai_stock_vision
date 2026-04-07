import matplotlib
matplotlib.use('TkAgg')

import tkinter as tk
from .gui.stock_viewer import StockViewer


def main():
    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()