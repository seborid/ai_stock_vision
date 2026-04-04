import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
import threading
from typing import Dict, Optional, Any
from datetime import datetime, timedelta
import os
from gui.constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT
from gui.styles import setup_styles
from gui.chart_manager import ChartManager
from gui.market_chart_manager import MarketChartManager
from api.quick_list import QuickListManager
from api.stock_api import StockDataAPI
from api.market_api import MarketDataAPI

matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False


class StockViewer:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("股票行情查看器")
        self.root.geometry("1600x800")
        setup_styles()
        self.api = StockDataAPI()
        self.market_api = MarketDataAPI()
        self.current_data: Optional[Dict[str, Any]] = None

        # 市场总览懒加载标记
        self._market_loaded = False
        self._market_loading = False

        self.quick_list_file = os.path.join(
            os.path.dirname(__file__), 'data', 'quick_list.json'
        )

        self.create_widgets()

        self.quick_list_manager = QuickListManager(
            self.quick_listbox,
            self.api,
            self.quick_list_file
        )
        self.quick_list_manager.set_stock_selected_callback(self.on_quick_list_stock_selected)
        self.quick_list_manager.load()
        self.load_default_data()
        self._start_realtime_timer()

    def create_widgets(self):
        self.root.configure(bg=COLORS['bg_secondary'])
        main_frame = tk.Frame(self.root, bg=COLORS['bg_secondary'], padx=5, pady=5)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=3)
        main_frame.columnconfigure(2, weight=0, minsize=260)
        main_frame.rowconfigure(0, weight=1)

        # ── 左面板 ──────────────────────────────────────
        left_panel = tk.Frame(main_frame, bg=COLORS['bg_secondary'])
        left_panel.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))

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
        self.code_entry.bind('<Return>', lambda e: self.search_stock())

        quick_list_frame = ttk.LabelFrame(left_panel, text="已保存股票", padding="10")
        quick_list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        left_panel.rowconfigure(1, weight=1)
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

        delete_btn = ttk.Button(
            quick_list_frame,
            text="删除选中",
            command=self.delete_from_quick_list
        )
        delete_btn.grid(row=1, column=0, columnspan=2, pady=(5, 0), sticky=(tk.W, tk.E))

        # ── 中心面板 — Notebook 标签页 ──────────────────
        center_panel = tk.Frame(main_frame, bg=COLORS['bg_secondary'])
        center_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        center_panel.columnconfigure(0, weight=1)
        center_panel.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(center_panel)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Tab 1: 个股行情
        self.stock_tab = tk.Frame(self.notebook, bg=COLORS['bg_secondary'])
        self.notebook.add(self.stock_tab, text="  个股行情  ")
        self.stock_tab.columnconfigure(0, weight=1)
        self.stock_tab.rowconfigure(2, weight=1)

        self.create_info_frame(self.stock_tab)
        self.create_detail_frame(self.stock_tab)
        self.create_chart_frame(self.stock_tab)

        # Tab 2: 市场总览
        self.market_tab = tk.Frame(self.notebook, bg=COLORS['bg_secondary'])
        self.notebook.add(self.market_tab, text="  市场总览  ")

        # 懒加载：首次切换到市场总览时才加载数据
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        # ── 右面板 — 聊天 ──────────────────────────────
        self.create_chat_panel(main_frame)

    # ─────────────────────────────────────────────────────
    # Tab 1: 个股行情（原有逻辑不变）
    # ─────────────────────────────────────────────────────

    def create_info_frame(self, parent):
        info_frame = tk.Frame(parent, bg='white', relief='flat', bd=1)
        info_frame.configure(highlightbackground='#dee2e6', highlightthickness=1)
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10), padx=5)

        info_inner = tk.Frame(info_frame, bg='white')
        info_inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        header_row = tk.Frame(info_inner, bg='white')
        header_row.pack(fill=tk.X, pady=(0, 5))

        self.name_label = tk.Label(
            header_row,
            text="--",
            font=('Arial', 28, 'bold'),
            bg='white', fg='#212529'
        )
        self.name_label.pack(side=tk.LEFT)

        self.code_badge = tk.Frame(header_row, bg='#e9ecef')
        self.code_badge.pack(side=tk.LEFT, padx=(10, 0))
        self.code_label_badge = tk.Label(
            self.code_badge,
            text="--",
            font=('Arial', 11, 'bold'),
            bg='#e9ecef', fg='#495057'
        )
        self.code_label_badge.pack(padx=10, pady=4)

        self.timestamp_label = tk.Label(
            header_row,
            text="",
            font=('Arial', 10),
            bg='white', fg='#6c757d'
        )
        self.timestamp_label.pack(side=tk.RIGHT)

        price_row = tk.Frame(info_inner, bg='white')
        price_row.pack(fill=tk.X, pady=(10, 0))

        self.price_label = tk.Label(
            price_row,
            text="--.--",
            font=('Arial', 36, 'bold'),
            bg='white', fg='black'
        )
        self.price_label.pack(side=tk.LEFT)

        self.change_badge = tk.Frame(price_row, bg='#6c757d')
        self.change_badge.pack(side=tk.LEFT, padx=(15, 0))
        self.change_label_badge = tk.Label(
            self.change_badge,
            text="--",
            font=('Arial', 14, 'bold'),
            bg='#6c757d', fg='white'
        )
        self.change_label_badge.pack(padx=12, pady=6)

        self.change_amount_label_modern = tk.Label(
            price_row,
            text="--",
            font=('Arial', 14),
            bg='white', fg='#6c757d'
        )
        self.change_amount_label_modern.pack(side=tk.LEFT, padx=(10, 0))

        action_row = tk.Frame(info_inner, bg='white')
        action_row.pack(fill=tk.X, pady=(12, 0))

        add_quick_btn = tk.Button(
            action_row,
            text="加入监控",
            font=('Arial', 11),
            bg='#f8f9fa', fg='#212529',
            relief='flat', padx=15, pady=8,
            cursor='hand2',
            command=self.add_to_quick_list
        )
        add_quick_btn.pack(side=tk.LEFT)

    def create_detail_frame(self, parent):
        detail_frame = ttk.LabelFrame(parent, text="详细信息", padding="10")
        detail_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        detail_labels = [
            ('今开', 'open_price'),
            ('昨收', 'prev_close'),
            ('最高', 'high_price'),
            ('最低', 'low_price'),
            ('成交量', 'volume'),
            ('行业', 'industry'),
        ]

        for i, (label_text, attr_name) in enumerate(detail_labels):
            row = i // 3
            col = (i % 3) * 2

            ttk.Label(
                detail_frame,
                text=f"{label_text}:",
                font=('Arial', 11)).grid(row=row, column=col, sticky=tk.W, padx=(0, 5))
            detail_label = ttk.Label(detail_frame, text="--", font=('Arial', 11))
            detail_label.grid(row=row, column=col + 1, sticky=tk.W, padx=(0, 30))

            setattr(self, f'{attr_name}_label', detail_label)

    def create_chart_frame(self, parent):
        chart_frame = tk.Frame(parent, bg='white', relief='flat', bd=1)
        chart_frame.configure(highlightbackground='#dee2e6', highlightthickness=1)
        chart_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=5)

        parent.rowconfigure(2, weight=1)
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(2, weight=1)

        button_frame = tk.Frame(chart_frame, bg='white')
        button_frame.grid(row=0, column=0, pady=(10, 10), sticky=tk.W, padx=15)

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

        tk.Button(
            chart_type_frame,
            text="实时行情",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=lambda: self.switch_chart_type('realtime')
        ).pack(side=tk.LEFT)

        period_frame = tk.Frame(button_frame, bg='white')
        period_frame.pack(side=tk.LEFT)

        periods = [('1年', 365), ('3月', 90), ('1月', 30), ('7天', 7)]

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

        self.chart_manager = ChartManager(chart_frame)
        self.chart_manager.period_buttons = period_frame.children

    # ─────────────────────────────────────────────────────
    # Tab 2: 市场总览
    # ─────────────────────────────────────────────────────

    def _on_tab_changed(self, event):
        """懒加载：首次切换到市场总览 Tab 时触发数据加载"""
        current = self.notebook.index(self.notebook.select())
        if current == 1 and not self._market_loaded and not self._market_loading:
            self.create_market_overview()
            self._load_market_data()

    def create_market_overview(self):
        """构建市场总览 Tab（工具栏 + 2×2 图表区域）"""
        self.market_tab.columnconfigure(0, weight=1)
        self.market_tab.rowconfigure(1, weight=1)

        # ── 工具栏 ──────────────────────────────────────
        toolbar = tk.Frame(self.market_tab, bg='white',
                           highlightbackground='#dee2e6', highlightthickness=1)
        toolbar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5), padx=5)

        toolbar_inner = tk.Frame(toolbar, bg='white')
        toolbar_inner.pack(fill=tk.X, padx=15, pady=8)

        tk.Label(toolbar_inner, text="日期:", font=('Arial', 11),
                 bg='white', fg='#495057').pack(side=tk.LEFT, padx=(0, 5))

        # 默认日期 = 最近交易日
        d = datetime.now()
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        default_date = d.strftime('%Y%m%d')

        self.market_date_entry = ttk.Entry(toolbar_inner, width=12)
        self.market_date_entry.insert(0, default_date)
        self.market_date_entry.pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            toolbar_inner,
            text="刷新市场数据",
            font=('Arial', 10),
            bg=COLORS['primary'], fg='white',
            relief='flat', padx=12, pady=5,
            cursor='hand2',
            command=self._on_market_refresh
        ).pack(side=tk.LEFT)

        self.market_status_label = tk.Label(
            toolbar_inner, text="", font=('Arial', 10),
            bg='white', fg='#6c757d'
        )
        self.market_status_label.pack(side=tk.RIGHT)

        # ── 图表区域 ────────────────────────────────────
        chart_area = tk.Frame(self.market_tab, bg='white', relief='flat', bd=1)
        chart_area.configure(highlightbackground='#dee2e6', highlightthickness=1)
        chart_area.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=(0, 5))

        self.market_chart_manager = MarketChartManager(chart_area)
        self.market_chart_manager.show_loading()

    def _on_market_refresh(self):
        """手动刷新按钮回调"""
        self._load_market_data()

    def _load_market_data(self):
        """在后台线程加载所有市场数据，然后回调主线程绘图"""
        if self._market_loading:
            return
        self._market_loading = True

        self.market_status_label.config(text="正在加载...")
        if hasattr(self, 'market_chart_manager') and self.market_chart_manager:
            self.market_chart_manager.show_loading()

        date_str = self.market_date_entry.get().strip() if hasattr(self, 'market_date_entry') else None
        month_str = date_str[:6] if date_str and len(date_str) >= 6 else None

        def _worker():
            sse_summary = None
            szse_summary = None
            sector = None
            area = None

            try:
                sse_summary = self.market_api.get_sse_summary()
            except Exception as e:
                print(f"沪市总貌加载失败: {e}")

            try:
                szse_summary = self.market_api.get_szse_summary(date=date_str)
            except Exception as e:
                print(f"深市总貌加载失败: {e}")

            try:
                sector = self.market_api.get_szse_sector_summary(
                    symbol="当年", date=month_str)
            except Exception as e:
                print(f"行业板块加载失败: {e}")

            try:
                area = self.market_api.get_szse_area_summary(date=month_str)
            except Exception as e:
                print(f"地区交易加载失败: {e}")

            self.root.after(0, self._on_market_data_ready,
                            sse_summary, szse_summary, sector, area)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_market_data_ready(self, sse_summary, szse_summary,
                              sector, area):
        """主线程回调：用获取到的数据更新图表"""
        self._market_loading = False
        self._market_loaded = True

        if not any([sse_summary is not None, szse_summary is not None,
                    sector is not None, area is not None]):
            self.market_status_label.config(text="数据加载失败")
            if hasattr(self, 'market_chart_manager') and self.market_chart_manager:
                self.market_chart_manager.show_error()
            return

        if hasattr(self, 'market_chart_manager') and self.market_chart_manager:
            dates = dict(self.market_api._data_dates)
            self.market_chart_manager.refresh_all(
                sse_summary, szse_summary, sector, area, dates)

        now_str = datetime.now().strftime('%H:%M:%S')
        self.market_status_label.config(text=f"更新于 {now_str}")

    # ─────────────────────────────────────────────────────
    # 聊天面板
    # ─────────────────────────────────────────────────────

    def create_chat_panel(self, parent):
        chat_panel = tk.Frame(parent, bg=COLORS['chat_bg'],
                              highlightbackground=COLORS['chat_border'],
                              highlightthickness=1)
        chat_panel.grid(row=0, column=2, sticky=(tk.W, tk.E, tk.N, tk.S),
                        padx=(5, 0))
        chat_panel.columnconfigure(0, weight=1)
        chat_panel.rowconfigure(1, weight=1)

        # Header
        header = tk.Label(
            chat_panel,
            text="OpenClaw AI 助手",
            font=('Arial', 13, 'bold'),
            bg=COLORS['chat_bg'], fg=COLORS['text_primary'],
            pady=10
        )
        header.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # Chat display
        chat_display_frame = tk.Frame(chat_panel, bg=COLORS['chat_bg'])
        chat_display_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S),
                                padx=5)
        chat_display_frame.columnconfigure(0, weight=1)
        chat_display_frame.rowconfigure(0, weight=1)

        self.chat_scroll = ttk.Scrollbar(chat_display_frame)
        self.chat_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))

        self.chat_display = tk.Text(
            chat_display_frame,
            wrap=tk.WORD,
            width=25,
            state='disabled',
            font=('Arial', 11),
            bg=COLORS['chat_bg'],
            fg=COLORS['text_primary'],
            relief='flat',
            yscrollcommand=self.chat_scroll.set,
            padx=8, pady=8
        )
        self.chat_display.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.chat_scroll.config(command=self.chat_display.yview)

        self.chat_display.tag_configure('user_msg', foreground=COLORS['chat_user'])
        self.chat_display.tag_configure('ai_msg', foreground=COLORS['chat_ai'])

        # Button frame
        button_frame = tk.Frame(chat_panel, bg=COLORS['chat_bg'])
        button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=5, pady=(5, 5))

        tk.Button(
            button_frame,
            text="总结新闻",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=self._summarize_news
        ).pack(side=tk.LEFT, padx=(0, 5))

        tk.Button(
            button_frame,
            text="手动提问",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=self._ask_question
        ).pack(side=tk.LEFT)

        # Input frame
        input_frame = tk.Frame(chat_panel, bg=COLORS['chat_bg'])
        input_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), padx=5, pady=(0, 5))
        input_frame.columnconfigure(0, weight=1)

        self.chat_entry = tk.Entry(
            input_frame,
            font=('Arial', 11),
            relief='flat',
            bg='#f8f9fa'
        )
        self.chat_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5), ipady=6)

        tk.Button(
            input_frame,
            text="发送",
            font=('Arial', 10),
            bg=COLORS['primary'], fg='white',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=self._send_message
        ).grid(row=0, column=1)

        self.chat_entry.bind('<Return>', lambda e: self._send_message())

        # Welcome message
        self._append_message('ai_msg', '你好！我是 OpenClaw AI 助手，可以帮你总结股票新闻。')

    def _append_message(self, tag, text):
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, text + '\n\n', tag)
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)

    def _send_message(self):
        text = self.chat_entry.get().strip()
        if not text:
            return
        self.chat_entry.delete(0, tk.END)
        self._append_message('user_msg', f'你: {text}')
        self._append_message('ai_msg', 'AI: [等待接入 OpenClaw API...]')

    def _summarize_news(self):
        if not self.current_data:
            self._append_message('ai_msg', '请先查询一只股票，我再为你总结新闻。')
            return
        stock_name = self.current_data.get('stock_name', '')
        self._append_message('ai_msg', f'正在为 {stock_name} 总结新闻... [功能开发中]')

    def _ask_question(self):
        self.chat_entry.focus_set()

    # ─────────────────────────────────────────────────────
    # 数据更新 & 交互
    # ─────────────────────────────────────────────────────

    def update_display(self, data: Dict[str, Any]):
        self.current_data = data
        self.name_label.config(text=data.get('stock_name', '--'))
        self.code_label_badge.config(text=data.get('stock_code', '--'))

        timestamp = data.get('timestamp', '')
        if timestamp:
            self.timestamp_label.config(text=f"更新时间: {timestamp}")
        else:
            self.timestamp_label.config(text="")

        change_percent = data.get('change_percent', '0')
        change_amount = data.get('change_amount', '0')
        current_price = data.get('current_price', '0')

        color = self.get_price_color(change_percent)

        self.price_label.config(text=current_price, fg=color)

        if change_percent.startswith('+'):
            badge_bg = COLORS['danger']
        elif change_percent.startswith('-'):
            badge_bg = COLORS['success']
        else:
            badge_bg = '#6c757d'

        self.change_badge.config(bg=badge_bg)
        self.change_label_badge.config(
            text=f"{change_percent}%",
            bg=badge_bg, fg='white'
        )

        self.change_amount_label_modern.config(
            text=f"{change_amount}",
            fg=color
        )

        detail_fields = [
            'open_price', 'prev_close', 'high_price',
            'low_price', 'volume', 'industry',
        ]

        for field in detail_fields:
            label = getattr(self, f'{field}_label')
            value = data.get(field, '--')
            label.config(text=value)

        if 'historical_data' in data:
            self.chart_manager.update_chart(data['historical_data'])

    def get_price_color(self, change_percent: str) -> str:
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
        stock_code = self.code_entry.get().strip()
        print("查询股票信息:" + stock_code)
        if not stock_code:
            messagebox.showwarning("提示", "请输入股票代码")
            return
        data = self.api.get_stock_by_code(stock_code)
        if data:
            self.update_display(data)
        else:
            messagebox.showerror("错误", f"未找到股票代码: {stock_code}")

    def load_default_data(self):
        codes = self.quick_list_manager.get_stock_codes()
        if not codes:
            return
        self.code_entry.insert(0, codes[0])
        # 优先用缓存，无缓存才调 API
        data = self.api.get_stock_from_cache(codes[0])
        if data:
            self.update_display(data)
        else:
            data = self.api.get_stock_by_code(codes[0])
            if data:
                self.update_display(data)

    def switch_chart_type(self, chart_type: str):
        self.chart_manager.switch_chart_type(chart_type)
        if chart_type == 'realtime':
            if self.current_data:
                stock_code = self.current_data.get('stock_code', '')
                realtime_data = self.api.load_realtime_data(stock_code)
                if realtime_data:
                    self.chart_manager.draw_realtime_chart(realtime_data)
                else:
                    self.chart_manager.ax.clear()
                    self.chart_manager.ax.text(0.5, 0.5, '暂无实时数据，请等待数据采集',
                                               ha='center', va='center',
                                               transform=self.chart_manager.ax.transAxes)
                    self.chart_manager.canvas.draw()
        elif self.current_data and 'historical_data' in self.current_data:
            self.chart_manager.update_chart(self.current_data['historical_data'])

    def select_period(self, days: int, btn: tk.Button):
        self.chart_manager.set_period(days, btn)
        if self.current_data and 'historical_data' in self.current_data:
            self.chart_manager.update_chart(self.current_data['historical_data'])

    def add_to_quick_list(self):
        if not self.current_data:
            messagebox.showwarning("提示", "请先查询一个股票")
            return

        stock_code = self.current_data.get('stock_code', '')
        stock_name = self.current_data.get('stock_name', '')

        self.quick_list_manager.add_stock(stock_code, stock_name)

    def delete_from_quick_list(self):
        self.quick_list_manager.delete_selected()

    def on_quick_list_stock_selected(self, stock_code: str):
        self.code_entry.delete(0, tk.END)
        self.code_entry.insert(0, stock_code)
        self.search_stock()

    # ─────────────────────────────────────────────────────
    # 实时刷新定时器
    # ─────────────────────────────────────────────────────

    def _start_realtime_timer(self):
        self._update_realtime()

    def _update_realtime(self):
        codes = self.quick_list_manager.get_stock_codes()
        if codes:
            try:
                df = self.api.fetch_all_realtime()
                if not df.empty:
                    results = self.api.save_realtime_snapshot(df, codes)
                    if results:
                        self._update_quick_list_display(results)
                        self._update_current_display(results)
                        if self.chart_manager.chart_type == 'realtime' and self.current_data:
                            stock_code = self.current_data.get('stock_code', '')
                            realtime_data = self.api.load_realtime_data(stock_code)
                            if realtime_data:
                                self.chart_manager.draw_realtime_chart(realtime_data)
            except Exception as e:
                print(f"实时数据更新失败: {e}")

        self.root.after(60000, self._update_realtime)

    def _update_current_display(self, results: dict):
        """用实时数据更新当前展示股票的价格和时间标签"""
        if not self.current_data:
            return
        stock_code = self.current_data.get('stock_code', '')
        info = results.get(stock_code)
        if not info:
            return

        price = info['price']
        change_percent = info['change_percent']
        change_amount = info['change_amount']

        color = self.get_price_color(str(change_percent))
        self.price_label.config(text=str(price), fg=color)

        cp_str = f"+{change_percent}" if change_percent > 0 else f"{change_percent}"
        if change_percent > 0:
            badge_bg = COLORS['danger']
        elif change_percent < 0:
            badge_bg = COLORS['success']
        else:
            badge_bg = '#6c757d'
        self.change_badge.config(bg=badge_bg)
        self.change_label_badge.config(text=f"{cp_str}%", bg=badge_bg, fg='white')

        ca_str = f"+{change_amount}" if change_amount > 0 else f"{change_amount}"
        self.change_amount_label_modern.config(text=ca_str, fg=color)

        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.timestamp_label.config(text=f"实时更新: {now_str}")

    def _update_quick_list_display(self, results: dict):
        """根据实时行情数据更新 quick_list 列表显示"""
        for i, stock in enumerate(self.quick_list_manager.stocks):
            code = stock['code']
            info = results.get(code)
            if info:
                change = info['change_percent']
                if change > 0:
                    arrow = "↑"
                elif change < 0:
                    arrow = "↓"
                else:
                    arrow = "→"
                display_text = f"{code} {info['name']} {arrow} {change}%"
                self.quick_listbox.delete(i)
                self.quick_listbox.insert(i, display_text)


def main():
    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
