"""
股票行情查看器 - Tkinter界面实现（左右布局）
支持显示股票基本信息、快速查询和matplotlib图表（K线图和走势线图）

重构版本：使用模块化设计，将功能分离到不同的模块中
"""
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
from typing import Dict, Optional, Any
import os

# 设置matplotlib中文字体支持
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

# 导入自定义模块
try:
    # 尝试相对导入（作为包使用时）
    from .constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT
    from .styles import setup_styles
    from .chart_manager import ChartManager
    from .quick_list import QuickListManager
except ImportError:
    # 回退到绝对导入（直接运行时）
    from constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT
    from styles import setup_styles
    from chart_manager import ChartManager
    from quick_list import QuickListManager


class StockViewer:
    """股票行情查看器主类（左右布局）"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("股票行情查看器")
        self.root.geometry("1200x800")

        # 配置ttk样式
        setup_styles()

        # 导入StockDataAPI
        try:
            from .stock_api import StockDataAPI
        except ImportError:
            from stock_api import StockDataAPI
        self.api = StockDataAPI()

        # 当前显示的股票数据
        self.current_data: Optional[Dict[str, Any]] = None

        # 快速查询列表保存文件
        self.quick_list_file = os.path.join(
            os.path.dirname(__file__), 'data', 'quick_list.json'
        )

        # 创建界面组件
        self.create_widgets()

        # 初始化快速列表管理器
        self.quick_list_manager = QuickListManager(
            self.quick_listbox,
            self.api,
            self.quick_list_file
        )
        self.quick_list_manager.set_stock_selected_callback(self.on_quick_list_stock_selected)

        # 加载快速查询列表
        self.quick_list_manager.load()

        # 加载默认数据
        self.load_default_data()

    def create_widgets(self):
        """创建所有界面组件（左右布局）"""
        # 设置根窗口背景
        self.root.configure(bg=COLORS['bg_secondary'])

        # 主框架
        main_frame = tk.Frame(self.root, bg=COLORS['bg_secondary'], padx=5, pady=5)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)  # 左侧
        main_frame.columnconfigure(1, weight=3)  # 右侧
        main_frame.rowconfigure(0, weight=1)

        # ========== 左侧面板（25%） ==========
        left_panel = tk.Frame(main_frame, bg=COLORS['bg_secondary'])
        left_panel.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))

        # 左侧顶部：快速查询
        quick_search_frame = ttk.LabelFrame(left_panel, text="快速查询", padding="10")
        quick_search_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(quick_search_frame, text="股票代码:").grid(row=0, column=0, sticky=tk.W)
        self.code_entry = ttk.Entry(quick_search_frame, width=15)
        self.code_entry.grid(row=1, column=0, pady=(5, 5))

        search_btn = ttk.Button(
            quick_search_frame,
            text="查询",
            command=self.search_stock
        )
        search_btn.grid(row=2, column=0, sticky=(tk.W, tk.E))

        # 绑定回车键查询
        self.code_entry.bind('<Return>', lambda e: self.search_stock())

        # 左侧中部：已保存股票列表
        quick_list_frame = ttk.LabelFrame(left_panel, text="已保存股票", padding="10")
        quick_list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        left_panel.rowconfigure(1, weight=1)

        # 创建列表框和滚动条
        list_scroll = ttk.Scrollbar(quick_list_frame)
        list_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))

        self.quick_listbox = tk.Listbox(
            quick_list_frame,
            width=20,
            height=15,
            yscrollcommand=list_scroll.set,
            font=('Arial', 11)
        )
        self.quick_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_scroll.config(command=self.quick_listbox.yview)

        quick_list_frame.rowconfigure(0, weight=1)
        quick_list_frame.columnconfigure(0, weight=1)

        # 删除按钮
        delete_btn = ttk.Button(
            quick_list_frame,
            text="删除选中",
            command=self.delete_from_quick_list
        )
        delete_btn.grid(row=1, column=0, columnspan=2, pady=(5, 0), sticky=(tk.W, tk.E))

        # ========== 右侧主内容区（75%） ==========
        right_panel = tk.Frame(main_frame, bg=COLORS['bg_secondary'])
        right_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_panel.columnconfigure(0, weight=1)

        # 右侧1: 股票信息框架
        self.create_info_frame(right_panel)

        # 右侧2: 详细信息框架
        self.create_detail_frame(right_panel)

        # 右侧3: 图表区域框架
        self.create_chart_frame(right_panel)

    def create_info_frame(self, parent):
        """创建股票信息框架"""
        info_frame = tk.Frame(parent, bg='white', relief='flat', bd=1)
        info_frame.configure(highlightbackground='#dee2e6', highlightthickness=1)
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10), padx=5)

        # Inner container with padding
        info_inner = tk.Frame(info_frame, bg='white')
        info_inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # 第一行：股票名称和代码badge
        header_row = tk.Frame(info_inner, bg='white')
        header_row.pack(fill=tk.X, pady=(0, 5))

        self.name_label = tk.Label(
            header_row,
            text="--",
            font=('Arial', 28, 'bold'),
            bg='white', fg='#212529'
        )
        self.name_label.pack(side=tk.LEFT)

        # 代码badge
        self.code_badge = tk.Frame(header_row, bg='#e9ecef')
        self.code_badge.pack(side=tk.LEFT, padx=(10, 0))
        self.code_label_badge = tk.Label(
            self.code_badge,
            text="--",
            font=('Arial', 11, 'bold'),
            bg='#e9ecef', fg='#495057'
        )
        self.code_label_badge.pack(padx=10, pady=4)

        # 时间戳
        self.timestamp_label = tk.Label(
            header_row,
            text="",
            font=('Arial', 10),
            bg='white', fg='#6c757d'
        )
        self.timestamp_label.pack(side=tk.RIGHT)

        # 第二行：价格和涨跌幅
        price_row = tk.Frame(info_inner, bg='white')
        price_row.pack(fill=tk.X, pady=(10, 0))

        self.price_label = tk.Label(
            price_row,
            text="--.--",
            font=('Arial', 36, 'bold'),
            bg='white', fg='black'
        )
        self.price_label.pack(side=tk.LEFT)

        # 涨跌幅badge
        self.change_badge = tk.Frame(price_row, bg='#6c757d')
        self.change_badge.pack(side=tk.LEFT, padx=(15, 0))
        self.change_label_badge = tk.Label(
            self.change_badge,
            text="--",
            font=('Arial', 14, 'bold'),
            bg='#6c757d', fg='white'
        )
        self.change_label_badge.pack(padx=12, pady=6)

        # 涨跌额
        self.change_amount_label_modern = tk.Label(
            price_row,
            text="--",
            font=('Arial', 14),
            bg='white', fg='#6c757d'
        )
        self.change_amount_label_modern.pack(side=tk.LEFT, padx=(10, 0))

        # 第三行：操作按钮
        action_row = tk.Frame(info_inner, bg='white')
        action_row.pack(fill=tk.X, pady=(12, 0))

        add_quick_btn = tk.Button(
            action_row,
            text="★ 加入监控",
            font=('Arial', 11),
            bg='#f8f9fa', fg='#212529',
            relief='flat', padx=15, pady=8,
            cursor='hand2',
            command=self.add_to_quick_list
        )
        add_quick_btn.pack(side=tk.LEFT)

    def create_detail_frame(self, parent):
        """创建详细信息框架"""
        detail_frame = ttk.LabelFrame(parent, text="详细信息", padding="10")
        detail_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 创建详细信息标签（3列2行布局）
        detail_labels = [
            ('今开', 'open_price'),
            ('昨收', 'prev_close'),
            ('最高', 'high_price'),
            ('最低', 'low_price'),
            ('成交量', 'volume'),
            ('成交额', 'amount')
        ]

        for i, (label_text, attr_name) in enumerate(detail_labels):
            row = i // 3
            col = (i % 3) * 2

            ttk.Label(detail_frame, text=f"{label_text}:", font=('Arial', 11)).grid(
                row=row, column=col, sticky=tk.W, padx=(0, 5)
            )
            detail_label = ttk.Label(detail_frame, text="--", font=('Arial', 11))
            detail_label.grid(row=row, column=col + 1, sticky=tk.W, padx=(0, 30))

            setattr(self, f'{attr_name}_label', detail_label)

    def create_chart_frame(self, parent):
        """创建图表区域框架"""
        chart_frame = tk.Frame(parent, bg='white', relief='flat', bd=1)
        chart_frame.configure(highlightbackground='#dee2e6', highlightthickness=1)
        chart_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=5)

        parent.rowconfigure(2, weight=1)
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(2, weight=1)

        # 图表切换按钮和时间选择器
        button_frame = tk.Frame(chart_frame, bg='white')
        button_frame.grid(row=0, column=0, pady=(10, 10), sticky=tk.W, padx=15)

        # 图表类型切换
        chart_type_frame = tk.Frame(button_frame, bg='white')
        chart_type_frame.pack(side=tk.LEFT, padx=(0, 20))

        tk.Button(
            chart_type_frame,
            text="K线图",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=lambda: self.switch_chart_type('candlestick')
        ).pack(side=tk.LEFT, padx=(0, 5))

        tk.Button(
            chart_type_frame,
            text="走势线图",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=lambda: self.switch_chart_type('line')
        ).pack(side=tk.LEFT)

        # 时间周期选择器
        period_frame = tk.Frame(button_frame, bg='white')
        period_frame.pack(side=tk.LEFT)

        periods = [('全部', 0), ('5天', 5), ('3天', 3)]

        for label, days in periods:
            btn = tk.Button(
                period_frame,
                text=label,
                font=('Arial', 10),
                bg='#e9ecef', fg='#495057',
                relief='flat', padx=12, pady=6,
                cursor='hand2'
            )
            btn.pack(side=tk.LEFT, padx=(0, 5))
            btn.bind('<Button-1>', lambda e, d=days, b=btn: self.select_period(d, b))

        # 创建图表管理器
        self.chart_manager = ChartManager(chart_frame)
        self.chart_manager.period_buttons = period_frame.children

    def update_display(self, data: Dict[str, Any]):
        """更新界面显示"""
        self.current_data = data

        # 更新股票名称和代码
        self.name_label.config(text=data.get('stock_name', '--'))
        self.code_label_badge.config(text=data.get('stock_code', '--'))

        # 更新时间戳
        timestamp = data.get('timestamp', '')
        if timestamp:
            self.timestamp_label.config(text=f"更新时间: {timestamp}")
        else:
            self.timestamp_label.config(text="")

        # 获取涨跌幅信息
        change_percent = data.get('change_percent', '0')
        change_amount = data.get('change_amount', '0')
        current_price = data.get('current_price', '0')

        # 确定颜色
        color = self.get_price_color(change_percent)

        # 更新价格标签
        self.price_label.config(text=current_price, fg=color)

        # 更新badge颜色
        if change_percent.startswith('+'):
            badge_bg = COLORS['danger']  # Red for up in China
        elif change_percent.startswith('-'):
            badge_bg = COLORS['success']  # Green for down in China
        else:
            badge_bg = '#6c757d'  # Gray for flat

        self.change_badge.config(bg=badge_bg)
        self.change_label_badge.config(
            text=f"{change_percent}%",
            bg=badge_bg, fg='white'
        )

        self.change_amount_label_modern.config(
            text=f"{change_amount}",
            fg=color
        )

        # 更新详细信息
        detail_fields = [
            'open_price', 'prev_close', 'high_price',
            'low_price', 'volume', 'amount'
        ]

        for field in detail_fields:
            label = getattr(self, f'{field}_label')
            value = data.get(field, '--')
            label.config(text=value)

        # 更新图表
        if 'historical_data' in data:
            self.chart_manager.update_chart(data['historical_data'])

    def get_price_color(self, change_percent: str) -> str:
        """根据涨跌幅获取颜色（中国股市标准：红涨绿跌）"""
        try:
            value = float(change_percent.replace('+', '').replace('%', ''))
            if value > 0:
                return COLOR_UP
            elif value < 0:
                return COLOR_DOWN
            else:
                return COLOR_FLAT
        except (ValueError, AttributeError):
            return COLOR_FLAT

    def search_stock(self):
        """查询股票"""
        stock_code = self.code_entry.get().strip()
        if not stock_code:
            messagebox.showwarning("提示", "请输入股票代码")
            return

        # 尝试从API获取数据
        data = self.api.get_stock_by_code(stock_code)

        if data and self.api.validate_stock_data(data):
            self.update_display(data)
        else:
            messagebox.showerror("错误", f"未找到股票代码: {stock_code}")

    def load_default_data(self):
        """加载默认数据"""
        data = self.api.load_example_data()
        if data:
            self.code_entry.insert(0, data.get('stock_code', ''))
            self.update_display(data)

    def switch_chart_type(self, chart_type: str):
        """切换图表类型"""
        self.chart_manager.switch_chart_type(chart_type)
        if self.current_data and 'historical_data' in self.current_data:
            self.chart_manager.update_chart(self.current_data['historical_data'])

    def select_period(self, days: int, btn: tk.Button):
        """选择时间周期"""
        self.chart_manager.set_period(days, btn)
        if self.current_data and 'historical_data' in self.current_data:
            self.chart_manager.update_chart(self.current_data['historical_data'])

    def add_to_quick_list(self):
        """将当前股票添加到快速查询列表"""
        if not self.current_data:
            messagebox.showwarning("提示", "请先查询一个股票")
            return

        stock_code = self.current_data.get('stock_code', '')
        stock_name = self.current_data.get('stock_name', '')

        self.quick_list_manager.add_stock(stock_code, stock_name)

    def delete_from_quick_list(self):
        """从快速查询列表中删除选中的股票"""
        self.quick_list_manager.delete_selected()

    def on_quick_list_stock_selected(self, stock_code: str):
        """快速列表股票选中回调"""
        # 清空输入框并查询
        self.code_entry.delete(0, tk.END)
        self.code_entry.insert(0, stock_code)
        self.search_stock()


def main():
    """主函数"""
    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
