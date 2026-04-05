import tkinter as tk
from tkinter import messagebox
import os
import json
from typing import List, Dict, Callable, Optional


class QuickListManager:
    def __init__(self, listbox: tk.Listbox, api, file_path: str):
        self.listbox = listbox
        self.api = api
        self.file_path = file_path
        self.stocks: List[Dict[str, str]] = []
        self.listbox.bind('<Double-Button-1>', self.on_double_click)
        self.on_stock_selected_callback: Optional[Callable] = None

    def set_stock_selected_callback(self, callback: Callable):
        self.on_stock_selected_callback = callback
    def add_stock(self, stock_code: str, stock_name: str):
        for item in self.stocks:
            if item['code'] == stock_code:
                messagebox.showinfo("提示", f"{stock_name}({stock_code}) 已在快速查询列表中")
                return

        self.stocks.append({
            'code': stock_code,
            'name': stock_name
        })
        self.update_display()
        self.save()
        messagebox.showinfo("成功", f"已将 {stock_name}({stock_code}) 添加到快速查询")

    def delete_selected(self):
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
        selection = self.listbox.curselection()
        if not selection:
            return

        index = selection[0]
        if 0 <= index < len(self.stocks):
            stock = self.stocks[index]
            if self.on_stock_selected_callback:
                self.on_stock_selected_callback(stock['code'])

    def update_display(self):
        self.listbox.delete(0, tk.END)
        for stock in self.stocks:
            code = stock['code']
            data = self.api.get_stock_by_code(code)
            if data:
                change_percent = data.get('change_percent', '0')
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

    def init_display(self):
        """启动时用缓存数据填充列表，不发网络请求"""
        self.listbox.delete(0, tk.END)
        for stock in self.stocks:
            code = stock['code']
            data = self.api.get_stock_from_cache(code)
            if data:
                change_percent = data.get('change_percent', '0')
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
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.stocks = data.get('stocks', [])
                    self.init_display()
        except Exception as e:
            print(f"加载快速查询列表失败: {e}")
            self.stocks = []

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump({'stocks': self.stocks}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存快速查询列表失败: {e}")

    def get_stock_codes(self) -> List[str]:
        return [stock['code'] for stock in self.stocks]
