"""
图表管理模块
负责所有图表的绘制和交互功能
"""
import tkinter as tk
import matplotlib.dates as mdates
from datetime import datetime
from typing import Dict, List, Any, Optional
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

try:
    from .constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT
except ImportError:
    from constants import COLORS, COLOR_UP, COLOR_DOWN, COLOR_FLAT


class ChartManager:
    """图表管理器 - 负责图表的绘制和交互"""

    def __init__(self, parent_frame: tk.Widget):
        """
        初始化图表管理器

        Args:
            parent_frame: 父容器
        """
        self.parent_frame = parent_frame
        self.chart_type = 'candlestick'  # 当前图表类型
        self.current_period = 0  # 当前时间周期 (0 = 全部)
        self.period_buttons = {}  # 周期按钮引用

        # 存储图表数据用于tooltip
        self.chart_data: Optional[Dict] = None
        self.tooltip_annotation = None

        # 创建matplotlib图表
        self.fig = Figure(figsize=(8, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        # 设置初始图形
        self.ax.set_title('股票价格走势')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('价格')
        self.ax.grid(True, alpha=0.3, color='#dee2e6', linestyle='-')

        # 创建画布并嵌入到tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 添加鼠标移动事件
        self.canvas.mpl_connect('motion_notify_event', self._on_chart_hover)

    def switch_chart_type(self, chart_type: str):
        """切换图表类型"""
        self.chart_type = chart_type

    def set_period(self, days: int, btn: tk.Button):
        """
        选择时间周期

        Args:
            days: 天数 (0表示全部)
            btn: 按钮引用
        """
        # 更新按钮样式
        for period_btn in self.period_buttons.values():
            period_btn.config(bg='#e9ecef', fg='#495057')
        btn.config(bg='#0061f2', fg='white')

        self.current_period = days

    def update_chart(self, historical_data: List[Dict[str, Any]]):
        """
        更新图表显示

        Args:
            historical_data: 历史数据列表
        """
        # 根据时间周期过滤数据
        if self.current_period > 0 and len(historical_data) > self.current_period:
            historical_data = historical_data[-self.current_period:]

        # 清除之前的图形
        self.ax.clear()
        # 清除tooltip
        self.tooltip_annotation = None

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

        for date, open_p, high, low, close in zip(dates, opens, highs, lows, closes):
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
            from matplotlib.patches import Rectangle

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

        # 存储数据用于tooltip
        self.chart_data = {
            'dates': dates,
            'prices': closes,
            'volumes': volumes
        }

        # 设置X轴为日期格式
        self.ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        self.ax.xaxis.set_major_locator(mdates.DayLocator())

        # 绘制折线图
        self.ax.plot(dates, closes, color=COLOR_UP, linewidth=2, marker='o', markersize=4)

        # 添加面积填充
        self.ax.fill_between(dates, closes, alpha=0.1, color=COLOR_UP)

        # 设置标题和标签
        self.ax.set_title('价格走势图')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('收盘价')
        self.ax.grid(True, alpha=0.3, color='#dee2e6', linestyle='-')

        # 美化边框
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_color('#dee2e6')
        self.ax.spines['bottom'].set_color('#dee2e6')

        # 自动调整日期标签
        self.fig.autofmt_xdate()

    def _on_chart_hover(self, event):
        """处理图表鼠标悬停事件"""
        if event.inaxes != self.ax or self.chart_data is None or self.chart_type != 'line':
            return

        # 找到最近的数据点
        if not self.chart_data.get('dates'):
            return

        # 转换鼠标位置到日期
        mouse_date = mdates.num2date(event.xdata)

        # 找到最近的日期
        dates = self.chart_data['dates']
        closest_idx = min(range(len(dates)),
                         key=lambda i: abs((dates[i] - mouse_date).total_seconds()))

        # 获取数据
        closest_date = dates[closest_idx]
        closest_price = self.chart_data['prices'][closest_idx]
        closest_volume = self.chart_data.get('volumes', [None])[closest_idx]

        # 重绘图表以清除之前的标注
        self.ax.clear()
        self._draw_line_chart_from_data(self.chart_data)

        # 绘制十字线
        self.ax.axhline(y=closest_price, color='#0061f2', linestyle='--', alpha=0.5, linewidth=1)
        self.ax.axvline(x=mdates.date2num(closest_date), color='#0061f2', linestyle='--', alpha=0.5, linewidth=1)

        # 创建tooltip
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
        """从存储的数据绘制线图（用于tooltip重绘）"""
        dates = chart_data['dates']
        closes = chart_data['prices']

        # 设置X轴为日期格式
        self.ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
        self.ax.xaxis.set_major_locator(mdates.DayLocator())

        # 绘制折线图
        self.ax.plot(dates, closes, color=COLOR_UP, linewidth=2, marker='o', markersize=4)

        # 添加面积填充
        self.ax.fill_between(dates, closes, alpha=0.1, color=COLOR_UP)

        # 设置标题和标签
        self.ax.set_title('价格走势图')
        self.ax.set_xlabel('日期')
        self.ax.set_ylabel('收盘价')
        self.ax.grid(True, alpha=0.3, color='#dee2e6', linestyle='-')

        # 美化边框
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_color('#dee2e6')
        self.ax.spines['bottom'].set_color('#dee2e6')

        # 自动调整日期标签
        self.fig.autofmt_xdate()
