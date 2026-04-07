import tkinter as tk
import matplotlib.dates as mdates
from datetime import datetime
from typing import Dict, List, Any
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from .constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT

class ChartManager:
    def __init__(self, parent_frame: tk.Widget):
        self.parent_frame = parent_frame
        self.chart_type = 'candlestick'
        self.current_period = 0
        self.period_buttons = {}
        self.fig = Figure(figsize=(8, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.ax.set_title('股票价格走势')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('价格')
        self.ax.grid(True, alpha=0.3, color='#dee2e6', linestyle='-')

        self.canvas = FigureCanvasTkAgg(self.fig, master=parent_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    def switch_chart_type(self, chart_type: str):
        self.chart_type = chart_type

    def set_period(self, days: int, btn: tk.Button):
        for period_btn in self.period_buttons.values():
            period_btn.config(bg='#e9ecef', fg='#495057')
        btn.config(bg='#0061f2', fg='white')

        self.current_period = days

    def update_chart(self, historical_data: List[Dict[str, Any]]):
        if self.current_period > 0 and len(historical_data) > self.current_period:
            historical_data = historical_data[-self.current_period:]
        self.ax.clear()
        if not historical_data:
            self.ax.text(0.5, 0.5, '暂无历史数据',
                        ha='center', va='center', transform=self.ax.transAxes)
            self.canvas.draw()
            return

        if self.chart_type == 'candlestick':
            self.draw_candlestick_chart(historical_data)
        elif self.chart_type == 'line':
            self.draw_line_chart(historical_data)

        self.canvas.draw()

    def draw_candlestick_chart(self, historical_data: List[Dict[str, Any]]):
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
        self.ax.xaxis.set_major_formatter(mdates.AutoDateFormatter(mdates.AutoDateLocator()))
        self.ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        width = 0.6

        for date, open_p, high, low, close in zip(dates, opens, highs, lows, closes):
            if close > open_p:
                color = COLOR_UP
            elif close < open_p:
                color = COLOR_DOWN
            else:
                color = COLOR_FLAT

            date_num = mdates.date2num(date)
            self.ax.plot([date_num, date_num], [low, high],
                        color=color, linewidth=1)

            from matplotlib.patches import Rectangle
            if close > open_p:
                height = close - open_p
                bottom = open_p
            elif close < open_p:
                height = open_p - close
                bottom = close
            else:
                height = 0.001
                bottom = close - 0.0005

            rect = Rectangle(
                (date_num - width / 2, bottom),
                width, height,
                facecolor=color, edgecolor=color
            )
            self.ax.add_patch(rect)

        self.ax.set_title('K线图')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('价格')
        self.ax.grid(True, alpha=0.3)

        self.fig.autofmt_xdate()

    def draw_line_chart(self, historical_data: List[Dict[str, Any]]):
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

        self.ax.xaxis.set_major_formatter(mdates.AutoDateFormatter(mdates.AutoDateLocator()))
        self.ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        self.ax.plot(dates, closes, color=COLOR_UP, linewidth=2, marker='o', markersize=4)
        self.ax.fill_between(dates, closes, alpha=0.1, color=COLOR_UP)
        self.ax.set_title('价格走势图')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('收盘价')
        self.ax.grid(True, alpha=0.3, color='#dee2e6', linestyle='-')

        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_color('#dee2e6')
        self.ax.spines['bottom'].set_color('#dee2e6')

        self.fig.autofmt_xdate()
