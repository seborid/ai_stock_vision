import tkinter as tk
import matplotlib.dates as mdates
from datetime import datetime
from typing import Dict, List, Any, Optional
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from gui.constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT

class ChartManager:
    def __init__(self, parent_frame: tk.Widget):
        self.parent_frame = parent_frame
        self.chart_type = 'candlestick'
        self.current_period = 0 
        self.period_buttons = {} 

        self.chart_data: Optional[Dict] = None
        self.tooltip_annotation = None

        self.fig = Figure(figsize=(8, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.ax.set_title('股票价格走势')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('价格')
        self.ax.grid(True, alpha=0.3, color='#dee2e6', linestyle='-')

        self.canvas = FigureCanvasTkAgg(self.fig, master=parent_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.canvas.mpl_connect('motion_notify_event', self._on_chart_hover)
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
        self.tooltip_annotation = None
        if not historical_data:
            self.ax.text(0.5, 0.5, '暂无历史数据',
                        ha='center', va='center', transform=self.ax.transAxes)
            self.canvas.draw()
            return

        if self.chart_type == 'candlestick':
            self.draw_candlestick_chart(historical_data)
        elif self.chart_type == 'line':
            self.draw_line_chart(historical_data)
        elif self.chart_type == 'realtime':
            # realtime 模式不通过 update_chart 调用，这里仅做占位
            pass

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
        volumes = []

        for item in historical_data:
            try:
                date_str = item.get('date', '')
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                dates.append(date_obj)
                closes.append(float(item.get('close', 0)))
                volumes.append(item.get('volume', ''))
            except (ValueError, AttributeError) as e:
                print(f"解析数据出错: {e}")
                continue

        if not dates:
            return

        self.chart_data = {
            'dates': dates,
            'prices': closes,
            'volumes': volumes
        }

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

    def _on_chart_hover(self, event):
        if event.inaxes != self.ax or self.chart_data is None:
            return
        if self.chart_type not in ('line', 'realtime'):
            return

        if not self.chart_data.get('dates'):
            return

        if self.chart_type == 'realtime':
            self._on_realtime_hover(event)
            return

        mouse_date = mdates.num2date(event.xdata)

        dates = self.chart_data['dates']
        closest_idx = min(range(len(dates)),
                         key=lambda i: abs((dates[i] - mouse_date).total_seconds()))
        closest_date = dates[closest_idx]
        closest_price = self.chart_data['prices'][closest_idx]
        closest_volume = self.chart_data.get('volumes', [None])[closest_idx]
        self.ax.clear()
        self._draw_line_chart_from_data(self.chart_data)
        self.ax.axhline(y=closest_price, color='#0061f2', linestyle='--', alpha=0.5, linewidth=1)
        self.ax.axvline(x=mdates.date2num(closest_date), color='#0061f2', linestyle='--', alpha=0.5, linewidth=1)

        date_str = closest_date.strftime('%Y-%m-%d')
        price_str = f'{closest_price:.2f}'
        volume_str = f'成交量: {closest_volume}' if closest_volume else ''
        tooltip_text = f'{date_str}\n价格: {price_str}\n{volume_str}'.strip()
        bbox_props = dict(boxstyle='round,pad=0.5', fc='yellow', alpha=0.8)
        self.ax.annotate(
            tooltip_text,
            xy=(event.xdata, event.ydata),
            xytext=(10, 10),
            textcoords='offset points',
            bbox=bbox_props,
            fontsize=9,
            arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0')
        )
        self.canvas.draw()

    def _draw_line_chart_from_data(self, chart_data):
        dates = chart_data['dates']
        closes = chart_data['prices']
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

    def draw_realtime_chart(self, data: dict):
        """绘制实时行情图表 - data 来自 load_realtime_data"""
        self.ax.clear()
        self.tooltip_annotation = None
        self.chart_type = 'realtime'

        points = data.get('points', [])
        if not points:
            self.ax.text(0.5, 0.5, '暂无实时数据',
                        ha='center', va='center', transform=self.ax.transAxes)
            self.canvas.draw()
            return

        times = []
        prices = []
        for p in points:
            time_str = p.get('time', '')
            try:
                t = datetime.strptime(time_str, '%H:%M:%S')
            except ValueError:
                continue
            times.append(t)
            prices.append(float(p.get('price', 0)))

        if not times:
            self.canvas.draw()
            return

        # 存储供 hover 使用
        self.chart_data = {
            'dates': times,
            'prices': prices,
            'points': points,
        }

        self._draw_realtime_from_data(times, prices)
        self.canvas.draw()

    def _draw_realtime_from_data(self, times, prices):
        import matplotlib.pyplot as plt
        self.ax.plot(times, prices, color='#0061f2', linewidth=2)
        self.ax.fill_between(times, prices, alpha=0.15, color='#0061f2')
        self.ax.set_title('实时行情')
        self.ax.set_xlabel('时间')
        self.ax.set_ylabel('价格')
        self.ax.grid(True, alpha=0.3, color='#dee2e6', linestyle='-')

        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_color('#dee2e6')
        self.ax.spines['bottom'].set_color('#dee2e6')

        # X轴时间格式化
        import matplotlib.dates as md
        self.ax.xaxis.set_major_formatter(md.DateFormatter('%H:%M'))
        self.fig.autofmt_xdate()

    def _on_realtime_hover(self, event):
        if not self.chart_data or not self.chart_data.get('dates'):
            return

        times = self.chart_data['dates']
        prices = self.chart_data['prices']
        points = self.chart_data.get('points', [])

        mouse_t = mdates.num2date(event.xdata)

        closest_idx = min(range(len(times)),
                         key=lambda i: abs((times[i] - mouse_t).total_seconds()))
        closest_time = times[closest_idx]
        closest_price = prices[closest_idx]

        self.ax.clear()
        self._draw_realtime_from_data(times, prices)

        self.ax.axhline(y=closest_price, color='#0061f2', linestyle='--', alpha=0.5, linewidth=1)
        self.ax.axvline(x=mdates.date2num(closest_time), color='#0061f2', linestyle='--', alpha=0.5, linewidth=1)

        time_str = closest_time.strftime('%H:%M:%S')
        point_info = points[closest_idx] if closest_idx < len(points) else {}
        vol = point_info.get('volume', 0)
        avg = point_info.get('avg_price', 0)
        tooltip_text = f'{time_str}\n价格: {closest_price:.2f}\n均 价: {avg:.2f}\n成交量: {vol}'
        bbox_props = dict(boxstyle='round,pad=0.5', fc='yellow', alpha=0.8)
        self.ax.annotate(
            tooltip_text,
            xy=(event.xdata, event.ydata),
            xytext=(10, 10),
            textcoords='offset points',
            bbox=bbox_props,
            fontsize=9,
            arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0')
        )
        self.canvas.draw()
