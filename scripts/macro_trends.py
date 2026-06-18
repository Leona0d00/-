#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本: 考研宏观趋势可视化 (2022-2025)
作者: 王传康
日期: 2026-06-18
功能: 生成3张交互式图表，回答"考研热度是否在降温？"
  图表1: 报名人数与录取人数双轴图 (柱状+折线)
  图表2: 报录比与录取率变化趋势 (双面板子图)
  图表3: 学硕与专硕招生结构变化 (100%堆叠柱状图)
数据来源: 教育部历年统计公报、研招网公开数据
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio

# 主题设置
pio.templates.default = 'plotly_white'

# 路径配置
BASE_DIR = Path(r"C:\Users\leonado\Desktop\数据可视化数据")
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "结果文档"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 学术配色
COLOR_BLUE = '#2B5C8F'
COLOR_GOLD = '#C4A45A'
COLOR_RED = '#C44E52'
COLOR_GREEN = '#4C9F70'
COLOR_ORANGE = '#E67E22'
COLOR_PURPLE = '#8E44AD'
PALETTE = [COLOR_BLUE, COLOR_GOLD, COLOR_RED, COLOR_GREEN, COLOR_ORANGE, COLOR_PURPLE]

# ============================================================
# 图表1: 报名人数与录取人数双轴趋势图
# ============================================================
def chart1_dual_axis():
    """双Y轴: 柱状图(报名人数) + 折线(录取人数)"""
    df_reg = pd.read_csv(DATA_DIR / "全国考研报名人数.csv", encoding='utf-8-sig')
    df_adm = pd.read_csv(DATA_DIR / "全国研究生录取人数.csv", encoding='utf-8-sig')

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 左Y轴: 报名人数柱状图
    fig.add_trace(
        go.Bar(
            x=df_reg['年份'].astype(str),
            y=df_reg['报名人数_万'],
            name='报名人数(万)',
            marker_color=COLOR_BLUE,
            text=df_reg['报名人数_万'],
            textposition='outside',
            textfont=dict(size=13, color=COLOR_BLUE),
            hovertemplate='<b>%{x}年</b><br>报名人数: %{y}万<extra></extra>'
        ),
        secondary_y=False
    )

    # 右Y轴: 硕士录取人数折线
    fig.add_trace(
        go.Scatter(
            x=df_adm['年份'].astype(str),
            y=df_adm['硕士录取人数_万'],
            name='硕士录取(万)',
            mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_RED),
            line=dict(width=3, color=COLOR_RED),
            text=df_adm['硕士录取人数_万'],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_RED),
            hovertemplate='<b>%{x}年</b><br>硕士录取: %{y}万<extra></extra>'
        ),
        secondary_y=True
    )

    fig.update_layout(
        title=dict(
            text='<b>2022-2025年全国考研报名人数与硕士录取人数</b>',
            font=dict(size=18, color=COLOR_BLUE),
            x=0.5
        ),
        xaxis=dict(title='年份', title_font=dict(size=13), tickfont=dict(size=12)),
        yaxis=dict(
            title='报名人数(万)',
            title_font=dict(size=13, color=COLOR_BLUE),
            tickfont=dict(size=11),
            range=[0, 550]
        ),
        yaxis2=dict(
            title='录取人数(万)',
            title_font=dict(size=13, color=COLOR_RED),
            tickfont=dict(size=11),
            range=[100, 135]
        ),
        legend=dict(x=0.02, y=0.98, font=dict(size=12)),
        hovermode='x unified',
        width=1000, height=600
    )

    outpath_html = OUTPUT_DIR / "宏观趋势_报名与录取双轴图.html"
    outpath_png = OUTPUT_DIR / "宏观趋势_报名与录取双轴图.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=700, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return fig


# ============================================================
# 图表2: 报录比与录取率变化趋势
# ============================================================
def chart2_ratio_trend():
    """双面板子图: 上方报录比趋势, 下方录取率趋势"""
    df = pd.read_csv(DATA_DIR / "考研报录比.csv", encoding='utf-8-sig')

    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('<b>考研整体报录比变化</b>', '<b>考研录取率变化(%)</b>'),
        vertical_spacing=0.15,
        row_heights=[1, 1]
    )

    # 上图: 报录比 (折线，不填充tozeroy以免填充到不可见区域)
    base_ratio = df['整体报录比'].min() - 0.3
    fill_vals_ratio = [base_ratio] * len(df)
    fig.add_trace(go.Scatter(
        x=pd.concat([df['年份'].astype(str), df['年份'].astype(str)[::-1]]),
        y=pd.concat([pd.Series(fill_vals_ratio), df['整体报录比'][::-1]]),
        fill='toself',
        fillcolor='rgba(196, 78, 82, 0.12)',
        line=dict(width=0),
        showlegend=False,
        hoverinfo='skip',
        mode='none'
    ), row=1, col=1)
    fig.add_trace(
        go.Scatter(
            x=df['年份'].astype(str), y=df['整体报录比'],
            mode='lines+markers+text',
            name='报录比',
            marker=dict(size=14, color=COLOR_RED),
            line=dict(width=3, color=COLOR_RED),
            text=[f'{v:.2f}' for v in df['整体报录比']],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_RED),
            hovertemplate='<b>%{x}年</b><br>报录比: %{y:.2f}:1<extra></extra>'
        ),
        row=1, col=1
    )

    # 下图: 录取率
    base_admit = df['录取率_pct'].min() - 2
    fill_vals_admit = [base_admit] * len(df)
    fig.add_trace(go.Scatter(
        x=pd.concat([df['年份'].astype(str), df['年份'].astype(str)[::-1]]),
        y=pd.concat([pd.Series(fill_vals_admit), df['录取率_pct'][::-1]]),
        fill='toself',
        fillcolor='rgba(76, 159, 112, 0.12)',
        line=dict(width=0),
        showlegend=False,
        hoverinfo='skip',
        mode='none'
    ), row=2, col=1)
    fig.add_trace(
        go.Scatter(
            x=df['年份'].astype(str), y=df['录取率_pct'],
            mode='lines+markers+text',
            name='录取率(%)',
            marker=dict(size=14, color=COLOR_GREEN),
            line=dict(width=3, color=COLOR_GREEN),
            text=[f'{v:.1f}%' for v in df['录取率_pct']],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_GREEN),
            hovertemplate='<b>%{x}年</b><br>录取率: %{y:.2f}%<extra></extra>'
        ),
        row=2, col=1
    )

    fig.update_layout(
        title=dict(
            text='<b>2022-2025年考研报录比与录取率变化趋势</b>',
            font=dict(size=18, color=COLOR_BLUE), x=0.5
        ),
        showlegend=False,
        hovermode='x unified',
        width=1000, height=700
    )

    fig.update_yaxes(title_text='报录比 (N:1)', row=1, col=1, title_font=dict(size=12),
                     range=[df['整体报录比'].min()-0.5, df['整体报录比'].max()+0.5])
    fig.update_yaxes(title_text='录取率 (%)', row=2, col=1, title_font=dict(size=12),
                     range=[df['录取率_pct'].min()-3, df['录取率_pct'].max()+3])
    fig.update_xaxes(title_text='年份', row=1, col=1, title_font=dict(size=12))
    fig.update_xaxes(title_text='年份', row=2, col=1, title_font=dict(size=12))

    outpath_html = OUTPUT_DIR / "宏观趋势_报录比与录取率.html"
    outpath_png = OUTPUT_DIR / "宏观趋势_报录比与录取率.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=800, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return fig


# ============================================================
# 图表3: 学术学位 vs 专业学位招生结构变化
# ============================================================
def chart3_degree_structure():
    """双线面积图: 学硕与专硕招生人数趋势 + 专硕占比"""
    df = pd.read_csv(DATA_DIR / "学术学位与专业学位招生比例.csv", encoding='utf-8-sig')

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 左Y轴: 学硕和专硕的绝对数量 (面积+折线)
    fig.add_trace(go.Scatter(
        name='学术学位硕士',
        x=df['年份'].astype(str),
        y=df['学术学位硕士_万'],
        mode='lines+markers+text',
        marker=dict(size=12, color=COLOR_BLUE),
        line=dict(width=3, color=COLOR_BLUE),
        text=[f'{v}万' for v in df['学术学位硕士_万']],
        textposition='bottom center',
        textfont=dict(size=11, color=COLOR_BLUE),
        fill='tozeroy',
        fillcolor='rgba(43, 92, 143, 0.10)',
        hovertemplate='<b>%{x}年</b><br>学术学位: %{y}万<extra></extra>'
    ), secondary_y=False)

    fig.add_trace(go.Scatter(
        name='专业学位硕士',
        x=df['年份'].astype(str),
        y=df['专业学位硕士_万'],
        mode='lines+markers+text',
        marker=dict(size=12, color=COLOR_GOLD),
        line=dict(width=3, color=COLOR_GOLD),
        text=[f'{v}万' for v in df['专业学位硕士_万']],
        textposition='top center',
        textfont=dict(size=11, color=COLOR_GOLD),
        fill='tozeroy',
        fillcolor='rgba(196, 164, 90, 0.10)',
        hovertemplate='<b>%{x}年</b><br>专业学位: %{y}万<extra></extra>'
    ), secondary_y=False)

    # 右Y轴: 专硕占比 (虚线)
    fig.add_trace(go.Scatter(
        name='专硕占比(%)',
        x=df['年份'].astype(str),
        y=df['专硕占比_pct'],
        mode='lines+markers+text',
        marker=dict(size=14, color=COLOR_RED, symbol='diamond'),
        line=dict(width=2.5, color=COLOR_RED, dash='dot'),
        text=[f'{v:.1f}%' for v in df['专硕占比_pct']],
        textposition='top center',
        textfont=dict(size=13, color=COLOR_RED),
        hovertemplate='<b>%{x}年</b><br>专硕占比: %{y:.1f}%<extra></extra>'
    ), secondary_y=True)

    fig.update_layout(
        title=dict(
            text='<b>2022-2025年学硕与专硕招生趋势及专硕占比变化</b>',
            font=dict(size=18, color=COLOR_BLUE), x=0.5
        ),
        xaxis=dict(title='年份', title_font=dict(size=13), tickfont=dict(size=12)),
        yaxis=dict(
            title='招生人数(万)',
            title_font=dict(size=13),
            tickfont=dict(size=11),
            range=[0, 130]
        ),
        yaxis2=dict(
            title='专硕占比(%)',
            title_font=dict(size=13, color=COLOR_RED),
            tickfont=dict(size=11),
            range=[50, 80]
        ),
        legend=dict(x=0.02, y=0.98, font=dict(size=11)),
        hovermode='x unified',
        width=1000, height=600
    )

    outpath_html = OUTPUT_DIR / "宏观趋势_学硕专硕结构.html"
    outpath_png = OUTPUT_DIR / "宏观趋势_学硕专硕结构.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=700, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return fig


# ============================================================
# 主程序
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("📊 考研宏观趋势可视化 — 图表生成中...")
    print("=" * 60)

    print("\n[1/3] 双轴趋势图: 报名人数 vs 录取人数")
    chart1_dual_axis()

    print("\n[2/3] 报录比与录取率变化趋势")
    chart2_ratio_trend()

    print("\n[3/3] 学硕与专硕招生结构变化")
    chart3_degree_structure()

    print("\n" + "=" * 60)
    print("✅ 宏观趋势3张图表已全部生成, 保存至 结果文档/ 目录")
    print("=" * 60)
