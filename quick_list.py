"""
快速查询列表管理模块
负责快速查询列表的增删改查和持久化
"""
import tkinter as tk
from tkinter import messagebox
import os
import json
from typing import List, Dict, Callable, Optional


class QuickListManager:
    """快速查询列表管理器"""

    def __init__(self, listbox: tk.Listbox, api, file_path: str):
        """
        初始化快速查询列表管理器

        Args:
            listbox: Listbox组件
            api: StockDataAPI实例
            file_path: 快速列表保存文件路径
        """
        self.listbox = listbox
        self.api = api
        self.file_path = file_path
        self.stocks: List[Dict[str, str]] = []  # [{code: '600519', name: '贵州茅台'}, ...]

        # 绑定双击事件
        self.listbox.bind('<Double-Button-1>', self.on_double_click)

        # 回调函数（可选）
        self.on_stock_selected_callback: Optional[Callable] = None

    def set_stock_selected_callback(self, callback: Callable):
        """设置股票选中回调函数"""
        self.on_stock_selected_callback = callback

    def add_stock(self, stock_code: str, stock_name: str):
        """
        添加股票到快速查询列表

        Args:
            stock_code: 股票代码
            stock_name: 股票名称
        """
        # 检查是否已存在
        for item in self.stocks:
            if item['code'] == stock_code:
                messagebox.showinfo("提示", f"{stock_name}({stock_code}) 已在快速查询列表中")
                return

        # 添加到列表
        self.stocks.append({
            'code': stock_code,
            'name': stock_name
        })

        # 更新列表框显示
        self.update_display()

        # 保存到文件
        self.save()

        messagebox.showinfo("成功", f"已将 {stock_name}({stock_code}) 添加到快速查询")

    def delete_selected(self):
        """删除选中的股票"""
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请选择要删除的股票")
            return

        index = selection[0]
        if 0 <= index < len(self.stocks):
            stock = self.stocks.pop(index)
            self.update_display()
            self.save()
            messagebox.showinfo("成功", f"已删除 {stock['name']}({stock['code']})")

    def on_double_click(self, event):
        """双击列表项时的处理"""
        selection = self.listbox.curselection()
        if not selection:
            return

        index = selection[0]
        if 0 <= index < len(self.stocks):
            stock = self.stocks[index]

            # 调用回调函数
            if self.on_stock_selected_callback:
                self.on_stock_selected_callback(stock['code'])

    def update_display(self):
        """更新列表框显示"""
        self.listbox.delete(0, tk.END)

        for stock in self.stocks:
            # 加载股票数据获取涨跌幅
            code = stock['code']
            data = self.api.get_stock_by_code(code)

            if data:
                change_percent = data.get('change_percent', '0')

                # 颜色标记
                if change_percent.startswith('+'):
                    arrow = "↑"
                elif change_percent.startswith('-'):
                    arrow = "↓"
                else:
                    arrow = "→"

                display_text = f"{stock['code']} {stock['name']} {arrow} {change_percent}%"
            else:
                display_text = f"{stock['code']} {stock['name']}"

            self.listbox.insert(tk.END, display_text)

    def load(self):
        """从文件加载快速查询列表"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.stocks = data.get('stocks', [])
                    self.update_display()
        except Exception as e:
            print(f"加载快速查询列表失败: {e}")
            self.stocks = []

    def save(self):
        """保存快速查询列表到文件"""
        try:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump({'stocks': self.stocks}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存快速查询列表失败: {e}")

    def get_stock_codes(self) -> List[str]:
        """获取所有股票代码列表"""
        return [stock['code'] for stock in self.stocks]
