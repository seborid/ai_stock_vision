import tkinter as tk
from tkinter import ttk
import threading
from datetime import datetime, timedelta
from typing import Optional

from ..constants import COLORS
from ..market_chart_manager import MarketChartManager
from ...api.market_api import MarketDataAPI


class MarketPanel:
    """市场总览面板 — 支持懒加载"""

    def __init__(self, parent: tk.Widget, root: tk.Tk):
        self._parent = parent
        self._root = root
        self._market_api = MarketDataAPI()
        self._market_loaded = False
        self._market_loading = False
        self._market_chart_manager: Optional[MarketChartManager] = None
        self._market_date_entry: Optional[ttk.Entry] = None
        self._market_status_label: Optional[tk.Label] = None

    # ── 懒加载接口 ───────────────────────────────────────

    def is_built(self) -> bool:
        return self._market_chart_manager is not None

    def is_loaded(self) -> bool:
        return self._market_loaded

    def build_ui(self):
        if self.is_built():
            return
        self._create_market_overview()

    def load_data(self):
        self._load_market_data()

    # ── UI 构建 ─────────────────────────────────────────

    def _create_market_overview(self):
        self._parent.columnconfigure(0, weight=1)
        self._parent.rowconfigure(1, weight=1)

        # 工具栏
        toolbar = tk.Frame(self._parent, bg='white',
                           highlightbackground='#dee2e6', highlightthickness=1)
        toolbar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5), padx=5)

        toolbar_inner = tk.Frame(toolbar, bg='white')
        toolbar_inner.pack(fill=tk.X, padx=15, pady=8)

        tk.Label(toolbar_inner, text="日期:", font=('Arial', 11),
                 bg='white', fg='#495057').pack(side=tk.LEFT, padx=(0, 5))

        d = datetime.now()
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        default_date = d.strftime('%Y%m%d')

        self._market_date_entry = ttk.Entry(toolbar_inner, width=12)
        self._market_date_entry.insert(0, default_date)
        self._market_date_entry.pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            toolbar_inner,
            text="刷新市场数据",
            font=('Arial', 10),
            bg=COLORS['primary'], fg='white',
            relief='flat', padx=12, pady=5,
            cursor='hand2',
            command=self._on_market_refresh
        ).pack(side=tk.LEFT)

        self._market_status_label = tk.Label(
            toolbar_inner, text="", font=('Arial', 10),
            bg='white', fg='#6c757d'
        )
        self._market_status_label.pack(side=tk.RIGHT)

        # 图表区域
        chart_area = tk.Frame(self._parent, bg='white', relief='flat', bd=1)
        chart_area.configure(highlightbackground='#dee2e6', highlightthickness=1)
        chart_area.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=(0, 5))

        self._market_chart_manager = MarketChartManager(chart_area)
        self._market_chart_manager.show_loading()

    # ── 数据加载 ─────────────────────────────────────────

    def _on_market_refresh(self):
        self._load_market_data()

    def _load_market_data(self):
        if self._market_loading:
            return
        self._market_loading = True

        if self._market_status_label:
            self._market_status_label.config(text="正在加载...")
        if self._market_chart_manager:
            self._market_chart_manager.show_loading()

        date_str = (self._market_date_entry.get().strip()
                    if self._market_date_entry else None)
        month_str = date_str[:6] if date_str and len(date_str) >= 6 else None

        def _worker():
            sse_summary = hot_follow = sector = area = None

            try:
                sse_summary = self._market_api.get_sse_summary()
            except Exception as e:
                print(f"沪市总貌加载失败: {e}")

            try:
                hot_follow = self._market_api.get_xq_hot_follow()
            except Exception as e:
                print(f"雪球热度加载失败: {e}")

            try:
                last_month = self._market_api._last_month_str()
                sector = self._market_api.get_szse_sector_summary(
                    symbol="当年", date=last_month)
            except Exception as e:
                print(f"行业板块加载失败: {e}")

            try:
                last_month = self._market_api._last_month_str()
                area = self._market_api.get_szse_area_summary(date=last_month)
            except Exception as e:
                print(f"地区交易加载失败: {e}")

            self._root.after(0, self._on_market_data_ready,
                            sse_summary, hot_follow, sector, area)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_market_data_ready(self, sse_summary, hot_follow, sector, area):
        self._market_loading = False
        self._market_loaded = True

        if not any([sse_summary is not None, hot_follow is not None,
                    sector is not None, area is not None]):
            if self._market_status_label:
                self._market_status_label.config(text="数据加载失败")
            if self._market_chart_manager:
                self._market_chart_manager.show_error()
            return

        if self._market_chart_manager:
            dates = dict(self._market_api._data_dates)
            self._market_chart_manager.refresh_all(
                sse_summary, hot_follow, sector, area, dates)

        now_str = datetime.now().strftime('%H:%M:%S')
        if self._market_status_label:
            self._market_status_label.config(text=f"更新于 {now_str}")
