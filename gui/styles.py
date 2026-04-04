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

    # Notebook Tab 样式
    style.configure('TNotebook', background='#f8f9fa', borderwidth=0)
    style.configure('TNotebook.Tab',
                    font=('Arial', 12, 'bold'),
                    padding=[20, 8],
                    background='#e9ecef',
                    foreground='#495057')
    style.map('TNotebook.Tab',
              background=[('selected', '#ffffff')],
              foreground=[('selected', '#0061f2')],
              expand=[('selected', [0, 0, 0, 2])])

    return style
