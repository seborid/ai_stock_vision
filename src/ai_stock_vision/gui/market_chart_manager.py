import tkinter as tk
import numpy as np
from typing import Optional
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.gridspec import GridSpec
from src.ai_stock_vision.gui.constants import MARKET_PALETTE, MARKET_CHART_COLORS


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
            'szse_bar':   self.fig.add_subplot(gs[0, 1]),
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

    # ── 2. 右上 — 深市总貌分组柱状图 ─────────────────────
    def draw_szse_bar(self, df: Optional[pd.DataFrame], date_str: str = ''):
        ax = self.axes['szse_bar']
        ax.clear()

        if df is None or df.empty:
            ax.text(0.5, 0.5, '暂无深市总貌数据', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        target_types = ['股票', '主板A股', '创业板A股', '基金', 'ETF', 'LOF']
        df_f = df[df['证券类别'].isin(target_types)].copy()
        if df_f.empty:
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center',
                    transform=ax.transAxes, fontsize=11, color='#adb5bd')
            self.canvas.draw_idle()
            return

        # 转为亿元
        def to_yi(series):
            return pd.to_numeric(series, errors='coerce').fillna(0) / 1e8

        total_mv = to_yi(df_f['总市值']).tolist()
        circ_mv = to_yi(df_f['流通市值']).tolist()
        labels = df_f['证券类别'].tolist()

        x = np.arange(len(labels))
        w = 0.35

        c_total = MARKET_PALETTE[0]   # 靛蓝
        c_circ = MARKET_PALETTE[2]    # 青蓝

        bars1 = ax.bar(x - w / 2, total_mv, w, label='总市值',
                       color=c_total, edgecolor='white', linewidth=0.5, zorder=3)
        bars2 = ax.bar(x + w / 2, circ_mv, w, label='流通市值',
                       color=c_circ, edgecolor='white', linewidth=0.5, zorder=3)

        # 数值标注
        for bar in bars1:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, h,
                        f'{h:,.0f}', ha='center', va='bottom', fontsize=7,
                        color=c_total, fontweight='bold')
        for bar in bars2:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, h,
                        f'{h:,.0f}', ha='center', va='bottom', fontsize=7,
                        color=c_circ, fontweight='bold')

        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=9)
        title_suffix = f' ({date_str})' if date_str else ''
        self._style_ax(ax, f'深市总貌  总市值 vs 流通市值 (亿元){title_suffix}')
        ax.legend(fontsize=8, loc='upper right', framealpha=0.9)
        ax.grid(axis='y', alpha=0.25, color=MARKET_CHART_COLORS['grid'], zorder=0)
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

    # ── 4. 左下 — 地区交易 Top10 水平柱状图 ─────────────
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
        df_plot = df_plot.sort_values(by=col_stock, ascending=True)

        areas = df_plot['地区'].tolist()
        values = (df_plot[col_stock] / 1e8).tolist()  # 转为亿元

        colors = [MARKET_PALETTE[i % len(MARKET_PALETTE)] for i in range(len(areas))]

        bars = ax.barh(areas, values, color=colors, height=0.65,
                       edgecolor='white', linewidth=0.5, zorder=3)

        # 柱尾标注金额
        mx = max(values) if values else 1
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() + mx * 0.02,
                    bar.get_y() + bar.get_height() / 2,
                    f'{val:,.0f}', va='center', fontsize=8,
                    color='#495057', fontweight='bold')

        title_suffix = f' ({date_str})' if date_str else ''
        self._style_ax(ax, f'地区交易 Top10 (亿元){title_suffix}')
        ax.set_xlim(0, mx * 1.25 if mx > 0 else 1)
        ax.tick_params(axis='y', labelsize=9)
        ax.tick_params(axis='x', labelsize=8)
        ax.grid(axis='x', alpha=0.2, color=MARKET_CHART_COLORS['grid'], zorder=0)
        self.canvas.draw_idle()

    # ── 一键刷新 ─────────────────────────────────────────
    def refresh_all(self, sse_summary, szse_summary, sector_df, area_df, dates=None):
        dates = dates or {}
        self.draw_sse_table(sse_summary, dates.get('sse_summary', ''))
        self.draw_szse_bar(szse_summary, dates.get('szse_summary', ''))
        self.draw_sector_pie(sector_df, dates.get('szse_sector', ''))
        self.draw_area_bar(area_df, dates.get('szse_area', ''))
