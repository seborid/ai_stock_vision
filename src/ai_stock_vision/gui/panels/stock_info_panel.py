import tkinter as tk
from tkinter import ttk
from typing import Optional, Dict, Any, Callable

from ..constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT


class StockInfoPanel:
    """股票信息展示面板 — 拥有 current_data 作为唯一数据源"""

    def __init__(self, parent: tk.Widget, on_add_to_quick_list: Callable[[], None]):
        self._on_add_to_quick_list = on_add_to_quick_list
        self.current_data: Optional[Dict[str, Any]] = None
        self._build_info_frame(parent)
        self._build_detail_frame(parent)

    # ── UI 构建 ─────────────────────────────────────────

    def _build_info_frame(self, parent):
        info_frame = tk.Frame(parent, bg='white', relief='flat', bd=1)
        info_frame.configure(highlightbackground='#dee2e6', highlightthickness=1)
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10), padx=5)

        info_inner = tk.Frame(info_frame, bg='white')
        info_inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        header_row = tk.Frame(info_inner, bg='white')
        header_row.pack(fill=tk.X, pady=(0, 5))

        self._name_label = tk.Label(
            header_row, text="--",
            font=('Arial', 28, 'bold'), bg='white', fg='#212529'
        )
        self._name_label.pack(side=tk.LEFT)

        self._code_badge = tk.Frame(header_row, bg='#e9ecef')
        self._code_badge.pack(side=tk.LEFT, padx=(10, 0))
        self._code_label_badge = tk.Label(
            self._code_badge, text="--",
            font=('Arial', 11, 'bold'), bg='#e9ecef', fg='#495057'
        )
        self._code_label_badge.pack(padx=10, pady=4)

        self._timestamp_label = tk.Label(
            header_row, text="",
            font=('Arial', 10), bg='white', fg='#6c757d'
        )
        self._timestamp_label.pack(side=tk.RIGHT)

        price_row = tk.Frame(info_inner, bg='white')
        price_row.pack(fill=tk.X, pady=(10, 0))

        self._price_label = tk.Label(
            price_row, text="--.--",
            font=('Arial', 36, 'bold'), bg='white', fg='black'
        )
        self._price_label.pack(side=tk.LEFT)

        self._change_badge = tk.Frame(price_row, bg='#6c757d')
        self._change_badge.pack(side=tk.LEFT, padx=(15, 0))
        self._change_label_badge = tk.Label(
            self._change_badge, text="--",
            font=('Arial', 14, 'bold'), bg='#6c757d', fg='white'
        )
        self._change_label_badge.pack(padx=12, pady=6)

        self._change_amount_label = tk.Label(
            price_row, text="--",
            font=('Arial', 14), bg='white', fg='#6c757d'
        )
        self._change_amount_label.pack(side=tk.LEFT, padx=(10, 0))

        action_row = tk.Frame(info_inner, bg='white')
        action_row.pack(fill=tk.X, pady=(12, 0))

        tk.Button(
            action_row,
            text="加入监控",
            font=('Arial', 11),
            bg='#f8f9fa', fg='#212529',
            relief='flat', padx=15, pady=8,
            cursor='hand2',
            command=self._on_add_to_quick_list
        ).pack(side=tk.LEFT)

    def _build_detail_frame(self, parent):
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

    # ── 公共方法 ─────────────────────────────────────────

    def update_display(self, data: Dict[str, Any]):
        self.current_data = data
        self._name_label.config(text=data.get('stock_name', '--'))
        self._code_label_badge.config(text=data.get('stock_code', '--'))

        timestamp = data.get('timestamp', '')
        self._timestamp_label.config(
            text=f"更新时间: {timestamp}" if timestamp else "")

        change_percent = data.get('change_percent', '0')
        change_amount = data.get('change_amount', '0')
        current_price = data.get('current_price', '0')

        color = self._get_price_color(change_percent)

        self._price_label.config(text=current_price, fg=color)

        if change_percent.startswith('+'):
            badge_bg = COLORS['danger']
        elif change_percent.startswith('-'):
            badge_bg = COLORS['success']
        else:
            badge_bg = '#6c757d'

        self._change_badge.config(bg=badge_bg)
        self._change_label_badge.config(
            text=f"{change_percent}%", bg=badge_bg, fg='white'
        )
        self._change_amount_label.config(text=f"{change_amount}", fg=color)

        detail_fields = [
            'open_price', 'prev_close', 'high_price',
            'low_price', 'volume', 'industry',
        ]
        for field in detail_fields:
            label = getattr(self, f'{field}_label')
            label.config(text=data.get(field, '--'))

    def get_current_data(self) -> Optional[Dict[str, Any]]:
        return self.current_data

    @staticmethod
    def _get_price_color(change_percent: str) -> str:
        try:
            value = float(change_percent.replace('+', '').replace('%', ''))
            if value > 0:
                return COLOR_UP
            elif value < 0:
                return COLOR_DOWN
            return COLOR_FLAT
        except (ValueError, AttributeError):
            return COLOR_FLAT
