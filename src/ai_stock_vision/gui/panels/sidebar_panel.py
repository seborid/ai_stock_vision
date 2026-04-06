import tkinter as tk
from tkinter import ttk, messagebox
import os
from typing import Callable, List

from ..constants import COLORS
from ...api.quick_list import QuickListManager
from ...api.stock_api import StockDataAPI


class SidebarPanel:
    """左侧面板 — 搜索 + 快速列表"""

    def __init__(self, parent: tk.Widget,
                 on_stock_searched: Callable[[str], None]):
        self._on_stock_searched = on_stock_searched
        self._api = StockDataAPI()
        self._build_ui(parent)
        self._init_quick_list()

    # ── UI 构建 ─────────────────────────────────────────

    def _build_ui(self, parent: tk.Widget):
        left_panel = tk.Frame(parent, bg=COLORS['bg_secondary'])
        left_panel.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))

        # 快速查询
        quick_search_frame = ttk.LabelFrame(left_panel, text="快速查询", padding="10")
        quick_search_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(quick_search_frame, text="股票代码:").grid(row=0, column=0, sticky=tk.W)
        self._code_entry = ttk.Entry(quick_search_frame, width=15)
        self._code_entry.grid(row=1, column=0, pady=(5, 5))

        search_btn = ttk.Button(
            quick_search_frame, text="查询",
            command=self._search_stock
        )
        search_btn.grid(row=2, column=0, sticky=(tk.W, tk.E))
        self._code_entry.bind('<Return>', lambda e: self._search_stock())

        # 已保存股票
        quick_list_frame = ttk.LabelFrame(left_panel, text="已保存股票", padding="10")
        quick_list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        left_panel.rowconfigure(1, weight=1)
        list_scroll = ttk.Scrollbar(quick_list_frame)
        list_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))

        self._quick_listbox = tk.Listbox(
            quick_list_frame,
            width=25, height=15,
            yscrollcommand=list_scroll.set,
            font=('Arial', 14)
        )
        self._quick_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_scroll.config(command=self._quick_listbox.yview)

        quick_list_frame.rowconfigure(0, weight=1)
        quick_list_frame.columnconfigure(0, weight=1)

        delete_btn = ttk.Button(
            quick_list_frame,
            text="删除选中",
            command=self._delete_from_quick_list
        )
        delete_btn.grid(row=1, column=0, columnspan=2, pady=(5, 0), sticky=(tk.W, tk.E))

    def _init_quick_list(self):
        data_dir = os.path.join(os.path.expanduser('~'), '.ai_stock_vision')
        os.makedirs(data_dir, exist_ok=True)
        quick_list_file = os.path.join(data_dir, 'quick_list.json')

        self._quick_list_manager = QuickListManager(
            self._quick_listbox, self._api, quick_list_file
        )
        self._quick_list_manager.set_stock_selected_callback(
            self._on_quick_list_stock_selected)
        self._quick_list_manager.load()

    # ── 公共方法 ─────────────────────────────────────────

    def set_code_entry(self, code: str):
        self._code_entry.delete(0, tk.END)
        self._code_entry.insert(0, code)

    def get_quick_list_codes(self) -> List[str]:
        return self._quick_list_manager.get_stock_codes()

    def add_stock(self, code: str, name: str):
        self._quick_list_manager.add_stock(code, name)

    def get_api(self) -> StockDataAPI:
        return self._api

    # ── 内部方法 ─────────────────────────────────────────

    def _search_stock(self):
        stock_code = self._code_entry.get().strip()
        print("查询股票信息:" + stock_code)
        if not stock_code:
            messagebox.showwarning("提示", "请输入股票代码")
            return
        self._on_stock_searched(stock_code)

    def _delete_from_quick_list(self):
        self._quick_list_manager.delete_selected()

    def _on_quick_list_stock_selected(self, stock_code: str):
        self.set_code_entry(stock_code)
        self._on_stock_searched(stock_code)
