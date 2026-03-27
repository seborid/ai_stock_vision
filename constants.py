"""
常量定义模块
包含颜色方案、字体设置等常量
"""

# 中国股市颜色标准
COLOR_UP = '#FF0000'      # 红色 - 上涨
COLOR_DOWN = '#00FF00'    # 绿色 - 下跌
COLOR_FLAT = '#808080'    # 灰色 - 平盘

# Modern color scheme
COLORS = {
    'bg_primary': '#ffffff',      # White background
    'bg_secondary': '#f8f9fa',    # Light gray panels
    'bg_accent': '#e9ecef',       # Badge backgrounds
    'text_primary': '#212529',    # Dark text
    'text_secondary': '#6c757d',  # Muted text
    'border': '#dee2e6',          # Subtle borders
    'primary': '#0061f2',         # Accent blue
    'success': '#28a745',         # Green
    'danger': '#dc3545',          # Red
}

# Professional font scale
FONTS = {
    'h1': ('Arial', 28, 'bold'),      # Stock name
    'h2': ('Arial', 32, 'bold'),      # Current price
    'h3': ('Arial', 16, 'bold'),      # Change indicators
    'body': ('Arial', 11, 'normal'),  # Labels
    'small': ('Arial', 10, 'normal')  # Secondary info
}
