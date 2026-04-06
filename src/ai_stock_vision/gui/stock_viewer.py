import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib

from .constants import COLORS
from .styles import setup_styles
from .panels.sidebar_panel import SidebarPanel
from .panels.stock_info_panel import StockInfoPanel
from .panels.chart_panel import ChartPanel
from .panels.chat_panel import ChatPanel
from .panels.market_panel import MarketPanel
from ..api.stock_api import StockDataAPI

matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False


class StockViewer:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("股票行情查看器")
        self.root.geometry("1700x800")
        setup_styles()
        self.api = StockDataAPI()

        self._build_layout()
        self._load_default_data()

    # ── 布局 ─────────────────────────────────────────────

    def _build_layout(self):
        self.root.configure(bg=COLORS['bg_secondary'])
        main_frame = tk.Frame(self.root, bg=COLORS['bg_secondary'], padx=5, pady=5)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1, minsize=60)
        main_frame.columnconfigure(1, weight=3)
        main_frame.columnconfigure(2, weight=0, minsize=320)
        main_frame.rowconfigure(0, weight=1)

        # 左侧面板
        self._sidebar = SidebarPanel(main_frame, on_stock_searched=self._on_stock_searched)

        # 中间区域
        center_panel = tk.Frame(main_frame, bg=COLORS['bg_secondary'])
        center_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        center_panel.columnconfigure(0, weight=1)
        center_panel.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(center_panel)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 个股行情 Tab
        stock_tab = tk.Frame(self.notebook, bg=COLORS['bg_secondary'])
        self.notebook.add(stock_tab, text="  个股行情  ")
        stock_tab.columnconfigure(0, weight=1)
        stock_tab.rowconfigure(2, weight=1)

        self._info_panel = StockInfoPanel(stock_tab, on_add_to_quick_list=self._on_add_to_quick_list)
        self._chart_panel = ChartPanel(stock_tab)

        # 市场总览 Tab
        market_tab = tk.Frame(self.notebook, bg=COLORS['bg_secondary'])
        self.notebook.add(market_tab, text="  市场总览  ")
        market_tab.columnconfigure(0, weight=1)
        market_tab.rowconfigure(0, weight=1)
        self._market_panel = MarketPanel(market_tab, self.root)

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        # 右侧聊天
        self._chat_panel = ChatPanel(main_frame, self.root, get_current_data=self._get_current_data)

    # ── 跨面板通信 ───────────────────────────────────────

    def _on_stock_searched(self, code: str):
        data = self.api.get_stock_by_code(code)
        if data:
            self._info_panel.update_display(data)
            self._chart_panel.update_chart(data)
        else:
            messagebox.showerror("错误", f"未找到股票代码: {code}")

    def _on_add_to_quick_list(self):
        data = self._info_panel.get_current_data()
        if not data:
            messagebox.showwarning("提示", "请先查询一个股票")
            return
        self._sidebar.add_stock(
            data.get('stock_code', ''),
            data.get('stock_name', '')
        )

    def _get_current_data(self):
        return self._info_panel.get_current_data()

    def _on_tab_changed(self, event):
        current = self.notebook.index(self.notebook.select())
        if current == 1 and not self._market_panel.is_built():
            self._market_panel.build_ui()
            self._market_panel.load_data()

    def _load_default_data(self):
        codes = self._sidebar.get_quick_list_codes()
        if not codes:
            return
        self._sidebar.set_code_entry(codes[0])
        data = self.api.get_stock_from_cache(codes[0])
        if not data:
            data = self.api.get_stock_by_code(codes[0])
        if data:
            self._info_panel.update_display(data)
            self._chart_panel.update_chart(data)


def main():
    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
