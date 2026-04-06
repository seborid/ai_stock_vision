import tkinter as tk
from typing import Optional
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.gridspec import GridSpec
from .constants import MARKET_PALETTE, MARKET_CHART_COLORS


class MarketChartManager:
    """管理市场总览页面的 4 个 matplotlib 图表（2×2 十字布局）"""

    def __init__(self, parent_frame: tk.Widget):
        self.parent_frame = parent_frame
        self.axes = {}
        self.canvas = None
        self._build_figure()

    def _build_figure(self):
        self.fig = Figure(figsize=(13, 9), dpi=100, facecolor='#fafbfc')
        gs = GridSpec(2, 2, figure=self.fig,
                      hspace=0.40, wspace=0.30,
                      left=0.07, right=0.96, top=0.95, bottom=0.06)

        self.axes = {
            'sse_table':  self.fig.add_subplot(gs[0, 0]),
            'xq_hot':     self.fig.add_subplot(gs[0, 1]),
            'area_bar':   self.fig.add_subplot(gs[1, 0]),
            'sector_pie': self.fig.add_subplot(gs[1, 1]),
        }

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.parent_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # ── 公共样式工具 ─────────────────────────────────────
    @staticmethod
    def _style_ax(ax, title: str):
        ax.set_facecolor('#fafbfc')
        ax.set_title(title, fontsize=13, fontweight='bold',
                     color=MARKET_CHART_COLORS['title'], pad=10)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color(MARKET_CHART_COLORS['grid'])
        ax.spines['bottom'].set_color(MARKET_CHART_COLORS['grid'])

    def show_loading(self):
        for ax in self.axes.values():
            ax.clear()
            ax.set_facecolor('#fafbfc')
            ax.text(0.5, 0.5, '加载中...', ha='center', va='center',
                    fontsize=14, color='#adb5bd', transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
        self.canvas.draw()

    def show_error(self, message: str = '数据加载失败'):
        for ax in self.axes.values():
            ax.clear()
            ax.set_facecolor('#fafbfc')
            ax.text(0.5, 0.5, message, ha='center', va='center',
                    fontsize=12, color='#dc3545', transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
        self.canvas.draw()

    # ── 1. 左上 — 沪市总貌数据表格 ──────────────────────
    def draw_sse_table(self, df: Optional[pd.DataFrame], date_str: str = ''):
        ax = self.axes['sse_table']
        ax.clear()
        ax.axis('off')

        if df is None or df.empty:
            ax.text(0.5, 0.5, '暂无沪市总貌数据', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        # 过滤掉"报告时间"行
        df_f = df[~df['项目'].str.contains('报告时间', na=False)].copy()
        if df_f.empty:
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        # 构建表格数据
        col_labels = df_f.columns.tolist()
        cell_text = []
        for _, row in df_f.iterrows():
            cell_text.append([str(v) for v in row])

        table = ax.table(
            cellText=cell_text,
            colLabels=col_labels,
            cellLoc='center',
            loc='center',
        )
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1.0, 1.3)

        # 表头样式：蓝色背景白字
        for j in range(len(col_labels)):
            cell = table[0, j]
            cell.set_facecolor('#4361ee')
            cell.set_text_props(color='white', fontweight='bold')

        # 交替行底色
        for i in range(1, len(cell_text) + 1):
            for j in range(len(col_labels)):
                cell = table[i, j]
                cell.set_facecolor('#f0f4ff' if i % 2 == 1 else '#ffffff')

        title = f'沪市总貌 ({date_str})' if date_str else '沪市总貌'
        ax.set_title(title, fontsize=13, fontweight='bold',
                     color=MARKET_CHART_COLORS['title'], pad=10)
        self.canvas.draw_idle()

    # ── 2. 右上 — 雪球热度 Top10 水平柱状图 ──────────────────
    def draw_xq_hot_follow(self, df: Optional[pd.DataFrame]):
        ax = self.axes['xq_hot']
        ax.clear()

        if df is None or df.empty:
            ax.text(0.5, 0.5, '暂无雪球热度数据', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        df_plot = df.copy()
        df_plot['关注'] = pd.to_numeric(df_plot['关注'], errors='coerce').fillna(0)
        df_plot = df_plot.sort_values(by='关注', ascending=True)

        labels = df_plot['股票简称'].tolist()
        follows = df_plot['关注'].tolist()
        prices = df_plot['最新价'].tolist()

        colors = [MARKET_PALETTE[i % len(MARKET_PALETTE)] for i in range(len(labels))]

        bars = ax.barh(labels, follows, color=colors, height=0.65,
                       edgecolor='white', linewidth=0.5, zorder=3)

        mx = max(follows) if follows else 1
        for bar, val, price in zip(bars, follows, prices):
            wan = val / 1e4
            ax.text(bar.get_width() + mx * 0.02,
                    bar.get_y() + bar.get_height() / 2,
                    f'{wan:.1f}万  ¥{price}',
                    va='center', fontsize=8, color='#495057', fontweight='bold')

        self._style_ax(ax, '雪球热度 Top10')
        ax.set_xlim(0, mx * 1.35 if mx > 0 else 1)
        ax.tick_params(axis='y', labelsize=9)
        ax.tick_params(axis='x', labelsize=8)
        ax.grid(axis='x', alpha=0.2, color=MARKET_CHART_COLORS['grid'], zorder=0)
        self.canvas.draw_idle()

    # ── 3. 右下 — 行业板块饼图 ─────────────────────────
    def draw_sector_pie(self, df: Optional[pd.DataFrame], date_str: str = ''):
        ax = self.axes['sector_pie']
        ax.clear()

        if df is None or df.empty:
            ax.text(0.5, 0.5, '暂无行业板块数据', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        col_pct = '成交股数-占总计'
        df_plot = df[df['项目名称'] != '合计'].copy()
        if col_pct not in df_plot.columns:
            ax.text(0.5, 0.5, '数据列缺失', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        df_plot[col_pct] = pd.to_numeric(df_plot[col_pct], errors='coerce')
        df_plot = df_plot.dropna(subset=[col_pct])
        df_plot = df_plot.sort_values(by=col_pct, ascending=False)

        # 前 7 详细，其余合并为"其他"
        top_n = 7
        if len(df_plot) > top_n:
            top_df = df_plot.head(top_n)
            other_val = df_plot.iloc[top_n:][col_pct].sum()
            other_row = pd.DataFrame({'项目名称': ['其他'], col_pct: [other_val]})
            plot_df = pd.concat([top_df[['项目名称', col_pct]], other_row], ignore_index=True)
        else:
            plot_df = df_plot[['项目名称', col_pct]].reset_index(drop=True)

        labels = plot_df['项目名称'].tolist()
        values = plot_df[col_pct].tolist()
        total = sum(values)
        if total == 0:
            ax.text(0.5, 0.5, '数据为零', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        colors = MARKET_PALETTE[:len(labels)]

        wedges, texts, autotexts = ax.pie(
            values, labels=None, autopct='%1.1f%%',
            colors=colors, startangle=90,
            pctdistance=0.78,
            wedgeprops=dict(edgecolor='white', linewidth=1.5)
        )
        for at in autotexts:
            at.set_fontsize(8)
            at.set_color('#495057')
            at.set_fontweight('bold')

        ax.legend(labels, loc='center left', bbox_to_anchor=(1.0, 0.5),
                  fontsize=8, frameon=False)
        title = f'行业板块成交股数占比 ({date_str})' if date_str else '行业板块成交股数占比'
        ax.set_title(title, fontsize=13, fontweight='bold',
                     color=MARKET_CHART_COLORS['title'], pad=10)
        self.canvas.draw_idle()

    # ── 4. 左下 — 地区交易 Top10 竖状柱状图 ─────────────
    def draw_area_bar(self, df: Optional[pd.DataFrame], date_str: str = ''):
        ax = self.axes['area_bar']
        ax.clear()

        if df is None or df.empty:
            ax.text(0.5, 0.5, '暂无地区交易数据', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        col_stock = '股票交易额'
        df_plot = df.head(10).copy()
        if col_stock not in df_plot.columns:
            ax.text(0.5, 0.5, '数据列缺失', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        df_plot[col_stock] = pd.to_numeric(df_plot[col_stock], errors='coerce').fillna(0)
        df_plot = df_plot.sort_values(by=col_stock, ascending=False)

        areas = df_plot['地区'].tolist()
        values = (df_plot[col_stock] / 1e8).tolist()  # 转为亿元

        colors = [MARKET_PALETTE[i % len(MARKET_PALETTE)] for i in range(len(areas))]

        bars = ax.bar(areas, values, color=colors, width=0.65,
                      edgecolor='white', linewidth=0.5, zorder=3)

        # 柱顶标注金额
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    f'{val:,.0f}', ha='center', va='bottom', fontsize=7,
                    color='#495057', fontweight='bold')

        title_suffix = f' ({date_str})' if date_str else ''
        self._style_ax(ax, f'地区交易 Top10 (亿元){title_suffix}')
        ax.tick_params(axis='x', labelsize=9, rotation=30)
        ax.tick_params(axis='y', labelsize=8)
        ax.grid(axis='y', alpha=0.2, color=MARKET_CHART_COLORS['grid'], zorder=0)
        self.canvas.draw_idle()

    # ── 一键刷新 ─────────────────────────────────────────
    def refresh_all(self, sse_summary, hot_follow_df, sector_df, area_df, dates=None):
        dates = dates or {}
        self.draw_sse_table(sse_summary, dates.get('sse_summary', ''))
        self.draw_xq_hot_follow(hot_follow_df)
        self.draw_sector_pie(sector_df, dates.get('szse_sector', ''))
        self.draw_area_bar(area_df, dates.get('szse_area', ''))
