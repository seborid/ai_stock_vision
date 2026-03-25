"""
股票行情查看器 - Tkinter界面实现（左右布局）
支持显示股票基本信息、快速查询和matplotlib图表（K线图和走势线图）
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
import matplotlib.dates as mdates
from datetime import datetime
from typing import Dict, List, Optional, Any
import os
import json

# 设置matplotlib中文字体支持
matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

# 中国股市颜色标准
COLOR_UP = '#FF0000'      # 红色 - 上涨
COLOR_DOWN = '#00FF00'    # 绿色 - 下跌
COLOR_FLAT = '#808080'    # 灰色 - 平盘


class StockViewer:
    """股票行情查看器主类（左右布局）"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("股票行情查看器")
        self.root.geometry("1200x800")

        # 导入StockDataAPI
        from stock_api import StockDataAPI
        self.api = StockDataAPI()

        # 当前显示的股票数据
        self.current_data: Optional[Dict[str, Any]] = None

        # 当前图表类型 ('candlestick' 或 'line')
        self.chart_type = 'candlestick'

        # 快速查询股票列表 [{code: '600519', name: '贵州茅台'}, ...]
        self.quick_stocks: List[Dict[str, str]] = []

        # 快速查询列表保存文件
        self.quick_list_file = os.path.join(
            os.path.dirname(__file__), 'data', 'quick_list.json'
        )

        # 创建界面组件
        self.create_widgets()

        # 加载快速查询列表
        self.load_quick_list()

        # 加载默认数据
        self.load_default_data()

    def create_widgets(self):
        """创建所有界面组件（左右布局）"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)  # 左侧
        main_frame.columnconfigure(1, weight=3)  # 右侧
        main_frame.rowconfigure(0, weight=1)

        # ========== 左侧面板（25%） ==========
        left_panel = ttk.Frame(main_frame)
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

        # 绑定双击事件
        self.quick_listbox.bind('<Double-Button-1>', self.on_quick_list_double_click)

        # 删除按钮
        delete_btn = ttk.Button(
            quick_list_frame,
            text="删除选中",
            command=self.delete_from_quick_list
        )
        delete_btn.grid(row=1, column=0, columnspan=2, pady=(5, 0), sticky=(tk.W, tk.E))

        # ========== 右侧主内容区（75%） ==========
        right_panel = ttk.Frame(main_frame)
        right_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_panel.columnconfigure(0, weight=1)

        # 右侧1: 股票信息框架
        info_frame = ttk.LabelFrame(right_panel, text="股票信息", padding="10")
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 第一行：股票名称和代码
        name_code_frame = ttk.Frame(info_frame)
        name_code_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))

        self.name_label = ttk.Label(
            name_code_frame,
            text="--",
            font=('Arial', 18, 'bold')
        )
        self.name_label.grid(row=0, column=0, sticky=tk.W)

        self.code_label = ttk.Label(
            name_code_frame,
            text="--",
            font=('Arial', 14)
        )
        self.code_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        # 第二行：当前价格
        self.price_label = tk.Label(
            info_frame,
            text="--.--",
            font=('Arial', 36, 'bold'),
            fg='black'
        )
        self.price_label.grid(row=1, column=0, pady=(10, 5), sticky=tk.W)

        # 第三行：涨跌幅和涨跌额
        change_frame = ttk.Frame(info_frame)
        change_frame.grid(row=2, column=0, sticky=tk.W)

        self.change_percent_label = tk.Label(
            change_frame,
            text="--%",
            font=('Arial', 16, 'bold'),
            fg='black'
        )
        self.change_percent_label.grid(row=0, column=0, sticky=tk.W)

        self.change_amount_label = tk.Label(
            change_frame,
            text="--",
            font=('Arial', 16),
            fg='black'
        )
        self.change_amount_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        # 第四行：添加到快速查询按钮
        add_quick_btn = ttk.Button(
            info_frame,
            text="➕ 加入快速查询",
            command=self.add_to_quick_list
        )
        add_quick_btn.grid(row=3, column=0, pady=(5, 0), sticky=tk.W)

        # 右侧2: 详细信息框架
        detail_frame = ttk.LabelFrame(right_panel, text="详细信息", padding="10")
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

        # 右侧3: 图表区域框架
        chart_frame = ttk.LabelFrame(right_panel, text="价格走势图", padding="10")
        chart_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        right_panel.rowconfigure(2, weight=1)
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(1, weight=1)

        # 图表切换按钮
        button_frame = ttk.Frame(chart_frame)
        button_frame.grid(row=0, column=0, pady=(0, 10))

        ttk.Button(
            button_frame,
            text="K线图",
            command=lambda: self.switch_chart_type('candlestick')
        ).grid(row=0, column=0, padx=(0, 5))

        ttk.Button(
            button_frame,
            text="走势线图",
            command=lambda: self.switch_chart_type('line')
        ).grid(row=0, column=1)

        # 创建matplotlib图表区域
        self.create_chart_area(chart_frame)

    def create_chart_area(self, parent_frame):
        """创建matplotlib图表区域"""
        # 创建matplotlib图形
        self.fig = Figure(figsize=(8, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        # 设置初始图形
        self.ax.set_title('股票价格走势')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('价格')
        self.ax.grid(True, alpha=0.3)

        # 创建画布并嵌入到tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    def update_display(self, data: Dict[str, Any]):
        """更新界面显示"""
        self.current_data = data

        # 更新股票名称和代码
        self.name_label.config(text=data.get('stock_name', '--'))
        self.code_label.config(text=data.get('stock_code', '--'))

        # 获取涨跌幅信息
        change_percent = data.get('change_percent', '0')
        change_amount = data.get('change_amount', '0')
        current_price = data.get('current_price', '0')

        # 确定颜色
        color = self.get_price_color(change_percent)

        # 更新价格标签
        self.price_label.config(text=current_price, fg=color)
        self.change_percent_label.config(
            text=f"{change_percent}%",
            fg=color
        )
        self.change_amount_label.config(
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
            self.update_chart(data['historical_data'])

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
        self.chart_type = chart_type
        if self.current_data and 'historical_data' in self.current_data:
            self.update_chart(self.current_data['historical_data'])

    def update_chart(self, historical_data: List[Dict[str, Any]]):
        """更新图表显示"""
        # 清除之前的图形
        self.ax.clear()

        if not historical_data:
            self.ax.text(0.5, 0.5, '暂无历史数据',
                        ha='center', va='center', transform=self.ax.transAxes)
            self.canvas.draw()
            return

        # 根据图表类型绘制
        if self.chart_type == 'candlestick':
            self.draw_candlestick_chart(historical_data)
        else:
            self.draw_line_chart(historical_data)

        self.canvas.draw()

    def draw_candlestick_chart(self, historical_data: List[Dict[str, Any]]):
        """绘制K线图"""
        # 准备数据
        dates = []
        opens = []
        highs = []
        lows = []
        closes = []

        for item in historical_data:
            try:
                date_str = item.get('date', '')
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                dates.append(date_obj)

                opens.append(float(item.get('open', 0)))
                highs.append(float(item.get('high', 0)))
                lows.append(float(item.get('low', 0)))
                closes.append(float(item.get('close', 0)))
            except (ValueError, AttributeError) as e:
                print(f"解析数据出错: {e}")
                continue

        if not dates:
            return

        # 设置X轴为日期格式
        self.ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        self.ax.xaxis.set_major_locator(mdates.DayLocator())

        # 绘制K线
        width = 0.6
        width2 = 0.1

        for i, (date, open_p, high, low, close) in enumerate(
            zip(dates, opens, highs, lows, closes)
        ):
            # 确定颜色（红涨绿跌）
            if close > open_p:
                color = COLOR_UP
            elif close < open_p:
                color = COLOR_DOWN
            else:
                color = COLOR_FLAT

            # 转换日期为matplotlib的日期格式
            date_num = mdates.date2num(date)

            # 绘制上下影线
            self.ax.plot([date_num, date_num], [low, high],
                        color=color, linewidth=1)

            # 绘制K线实体
            if close > open_p:  # 阳线
                height = close - open_p
                bottom = open_p
            elif close < open_p:  # 阴线
                height = open_p - close
                bottom = close
            else:  # 平盘
                height = 0.001
                bottom = close - 0.0005

            rect = Rectangle(
                (date_num - width / 2, bottom),
                width, height,
                facecolor=color, edgecolor=color
            )
            self.ax.add_patch(rect)

        # 设置标题和标签
        self.ax.set_title('K线图')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('价格')
        self.ax.grid(True, alpha=0.3)

        # 自动调整日期标签
        self.fig.autofmt_xdate()

    def draw_line_chart(self, historical_data: List[Dict[str, Any]]):
        """绘制价格走势线图"""
        # 准备数据
        dates = []
        closes = []

        for item in historical_data:
            try:
                date_str = item.get('date', '')
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                dates.append(date_obj)
                closes.append(float(item.get('close', 0)))
            except (ValueError, AttributeError) as e:
                print(f"解析数据出错: {e}")
                continue

        if not dates:
            return

        # 设置X轴为日期格式
        self.ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        self.ax.xaxis.set_major_locator(mdates.DayLocator())

        # 绘制折线图
        self.ax.plot(dates, closes, color=COLOR_UP, linewidth=2, marker='o', markersize=4)

        # 设置标题和标签
        self.ax.set_title('价格走势图')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('收盘价')
        self.ax.grid(True, alpha=0.3)

        # 自动调整日期标签
        self.fig.autofmt_xdate()

    # ========== 快速查询相关方法 ==========

    def add_to_quick_list(self):
        """将当前股票添加到快速查询列表"""
        if not self.current_data:
            messagebox.showwarning("提示", "请先查询一个股票")
            return

        stock_code = self.current_data.get('stock_code', '')
        stock_name = self.current_data.get('stock_name', '')

        # 检查是否已存在
        for item in self.quick_stocks:
            if item['code'] == stock_code:
                messagebox.showinfo("提示", f"{stock_name}({stock_code}) 已在快速查询列表中")
                return

        # 添加到列表
        self.quick_stocks.append({
            'code': stock_code,
            'name': stock_name
        })

        # 更新列表框显示
        self.update_quick_listbox()

        # 保存到文件
        self.save_quick_list()

        messagebox.showinfo("成功", f"已将 {stock_name}({stock_code}) 添加到快速查询")

    def delete_from_quick_list(self):
        """从快速查询列表中删除选中的股票"""
        selection = self.quick_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请选择要删除的股票")
            return

        index = selection[0]
        if 0 <= index < len(self.quick_stocks):
            stock = self.quick_stocks.pop(index)
            self.update_quick_listbox()
            self.save_quick_list()
            messagebox.showinfo("成功", f"已删除 {stock['name']}({stock['code']})")

    def on_quick_list_double_click(self, event):
        """双击快速列表项时的处理"""
        selection = self.quick_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        if 0 <= index < len(self.quick_stocks):
            stock = self.quick_stocks[index]
            # 清空输入框并查询
            self.code_entry.delete(0, tk.END)
            self.code_entry.insert(0, stock['code'])
            self.search_stock()

    def update_quick_listbox(self):
        """更新快速查询列表框显示"""
        self.quick_listbox.delete(0, tk.END)
        for stock in self.quick_stocks:
            self.quick_listbox.insert(tk.END, f"{stock['code']}\n{stock['name']}")

    def load_quick_list(self):
        """从文件加载快速查询列表"""
        try:
            if os.path.exists(self.quick_list_file):
                with open(self.quick_list_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.quick_stocks = data.get('stocks', [])
                    self.update_quick_listbox()
        except Exception as e:
            print(f"加载快速查询列表失败: {e}")
            self.quick_stocks = []

    def save_quick_list(self):
        """保存快速查询列表到文件"""
        try:
            os.makedirs(os.path.dirname(self.quick_list_file), exist_ok=True)
            with open(self.quick_list_file, 'w', encoding='utf-8') as f:
                json.dump({'stocks': self.quick_stocks}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存快速查询列表失败: {e}")


def main():
    """主函数"""
    root = tk.Tk()
    app = StockViewer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
