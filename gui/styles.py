import tkinter.ttk as ttk
from gui.constants import COLORS


def setup_styles():
    style = ttk.Style()
    style.configure('Card.TFrame', background='white', relief='flat')
    style.configure('Panel.TFrame', background='#f8f9fa')
    style.configure('Title.TLabel', font=('Arial', 28, 'bold'), foreground='#212529', background='white')
    style.configure('Subtitle.TLabel', font=('Arial', 14), foreground='#6c757d', background='white')
    style.configure('Primary.TButton', font=('Arial', 11), foreground='#0061f2')
    style.map('Primary.TButton', background=[('active', '#e7f1ff')])
    return style
