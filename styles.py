"""
样式设置模块
包含 ttk 样式配置
"""
import tkinter.ttk as ttk

try:
    from .constants import COLORS
except ImportError:
    from constants import COLORS


def setup_styles():
    """配置自定义 ttk 样式"""
    style = ttk.Style()

    # Frame styles
    style.configure('Card.TFrame', background='white', relief='flat')
    style.configure('Panel.TFrame', background='#f8f9fa')

    # Label styles
    style.configure('Title.TLabel', font=('Arial', 28, 'bold'), foreground='#212529', background='white')
    style.configure('Subtitle.TLabel', font=('Arial', 14), foreground='#6c757d', background='white')

    # Button styles
    style.configure('Primary.TButton', font=('Arial', 11), foreground='#0061f2')
    style.map('Primary.TButton', background=[('active', '#e7f1ff')])

    return style
