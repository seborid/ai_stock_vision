import tkinter as tk
from typing import Dict, List, Any, Optional

from ..chart_manager import ChartManager


class ChartPanel:
    """图表区域面板 — 内部缓存 historical_data，切换类型/周期时自动重绘"""

    def __init__(self, parent: tk.Widget):
        self._cached_historical_data: Optional[List[Dict[str, Any]]] = None
        self._build_ui(parent)

    # ── UI 构建 ─────────────────────────────────────────

    def _build_ui(self, parent: tk.Widget):
        chart_frame = tk.Frame(parent, bg='white', relief='flat', bd=1)
        chart_frame.configure(highlightbackground='#dee2e6', highlightthickness=1)
        chart_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S),
                         pady=(0, 10), padx=5)

        parent.rowconfigure(2, weight=1)
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(2, weight=1)

        button_frame = tk.Frame(chart_frame, bg='white')
        button_frame.grid(row=0, column=0, pady=(10, 10), sticky=tk.W, padx=15)

        # Chart type buttons
        chart_type_frame = tk.Frame(button_frame, bg='white')
        chart_type_frame.pack(side=tk.LEFT, padx=(0, 20))

        tk.Button(
            chart_type_frame,
            text="K线图",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=lambda: self._switch_chart_type('candlestick')
        ).pack(side=tk.LEFT, padx=(0, 5))

        tk.Button(
            chart_type_frame,
            text="走势线图",
            font=('Arial', 10),
            bg='#e9ecef', fg='#495057',
            relief='flat', padx=12, pady=6,
            cursor='hand2',
            command=lambda: self._switch_chart_type('line')
        ).pack(side=tk.LEFT)

        # Period buttons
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
            btn.bind('<Button-1>', lambda e, d=days, b=btn: self._select_period(d, b))

        self._chart_manager = ChartManager(chart_frame)
        self._chart_manager.period_buttons = period_frame.children

    # ── 公共方法 ─────────────────────────────────────────

    def update_chart(self, data: Dict[str, Any]):
        """接收完整股票数据，提取 historical_data 并缓存后绘图"""
        historical_data = data.get('historical_data', [])
        self._cached_historical_data = historical_data
        self._chart_manager.update_chart(historical_data)

    # ── 内部方法 ─────────────────────────────────────────

    def _switch_chart_type(self, chart_type: str):
        self._chart_manager.switch_chart_type(chart_type)
        if self._cached_historical_data is not None:
            self._chart_manager.update_chart(self._cached_historical_data)

    def _select_period(self, days: int, btn: tk.Button):
        self._chart_manager.set_period(days, btn)
        if self._cached_historical_data is not None:
            self._chart_manager.update_chart(self._cached_historical_data)
