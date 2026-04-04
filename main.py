import sys
import tkinter as tk
from tkinter import messagebox
from gui.stock_viewer import StockViewer

sys.path.insert(0, '/Users/seborid/python/bdv')
root = tk.Tk()
app = StockViewer(root)
root.mainloop()