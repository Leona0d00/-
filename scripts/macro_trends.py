#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本: 考研宏观趋势可视化 (2022-2025)
作者: 王传康
日期: 2026-06-18
功能: 生成3张交互式图表，回答"考研热度是否在降温？"
  图表1: 报名人数与录取人数双轴图 (柱状+折线)
  图表2: 报录比与录取率变化趋势 (双面板子图)
  图表3: 学硕与专硕招生结构变化 (面积图)
数据来源: 教育部历年统计公报、研招网公开数据
风格: 暖色活版印刷 (赤陶 · 铁锈红 · 琥珀 · 鼠尾草绿 · 骨白底)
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

# 暖色活版印刷主题
pio.templates.default = 'plotly_white'

# 路径配置
BASE_DIR = Path(r"C:\Users\leonado\Desktop\数据可视化期末作业")
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "结果文档"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 暖色活版印刷配色
COLOR_TERRACOTTA = '#C4734F'   # 赤陶 — 主强调色
COLOR_AMBER = '#D4943A'       # 琥珀 — 次要强调
COLOR_RUST = '#A0523C'        # 铁锈红 — 对比色
COLOR_SAGE = '#8B9A7B'        # 鼠尾草绿 — 辅助色
COLOR_INK = '#3B2F2F'         # 深棕墨 — 文字
COLOR_INK_LIGHT = '#6B5B5B'   # 浅墨 — 辅助文字
COLOR_BONE = '#F5F0E8'        # 骨白 — 背景
COLOR_PARCHMENT = '#EDE4D3'   # 羊皮纸 — 边框
PALETTE = [COLOR_TERRACOTTA, COLOR_RUST, COLOR_AMBER, COLOR_SAGE, '#7B8FA1', COLOR_INK_LIGHT]

# 字体
FONT_FAMILY = "'EB Garamond', 'Noto Serif SC', Georgia, serif"

# ============================================================
# 图表1: 报名人数与录取人数双轴趋势图
# ============================================================
def chart1_dual_axis():
    """双Y轴: 柱状图(报名人数) + 折线(录取人数)"""
    df_reg = pd.read_csv(DATA_DIR / "全国考研报名人数.csv", encoding='utf-8-sig')
    df_adm = pd.read_csv(DATA_DIR / "全国研究生录取人数.csv", encoding='utf-8-sig')

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=df_reg['年份'].astype(str),
            y=df_reg['报名人数_万'],
            name='报名人数(万)',
            marker_color=COLOR_TERRACOTTA,
            text=df_reg['报名人数_万'],
            textposition='outside',
            textfont=dict(size=13, color=COLOR_TERRACOTTA, family=FONT_FAMILY),
            hovertemplate='<b>%{x}年</b><br>报名人数: %{y}万<extra></extra>'
        ),
        secondary_y=False
    )

    fig.add_trace(
        go.Scatter(
            x=df_adm['年份'].astype(str),
            y=df_adm['硕士录取人数_万'],
            name='硕士录取(万)',
            mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_RUST),
            line=dict(width=3, color=COLOR_RUST),
            text=df_adm['硕士录取人数_万'],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_RUST, family=FONT_FAMILY),
            hovertemplate='<b>%{x}年</b><br>硕士录取: %{y}万<extra></extra>'
        ),
        secondary_y=True
    )

    fig.update_layout(
        title=dict(
            text='<b>全国考研报名人数与硕士录取人数</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2022–2025 · 报名与录取双轴趋势</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY),
            x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(title='年份', title_font=dict(size=13), tickfont=dict(size=12),
                   gridcolor='rgba(59,47,47,0.06)'),
        yaxis=dict(title='报名人数(万)', title_font=dict(size=13, color=COLOR_TERRACOTTA),
                   tickfont=dict(size=11), range=[0, 550], gridcolor='rgba(59,47,47,0.06)'),
        yaxis2=dict(title='录取人数(万)', title_font=dict(size=13, color=COLOR_RUST),
                   tickfont=dict(size=11), range=[100, 135], gridcolor='rgba(59,47,47,0.03)'),
        legend=dict(x=0.02, y=0.98, font=dict(size=12, family=FONT_FAMILY),
                    bgcolor='rgba(245,240,232,0.8)', bordercolor=COLOR_PARCHMENT,
                    orientation='h'),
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

    # 上图: 报录比 (填充区域)
    base_ratio = df['整体报录比'].min() - 0.3
    fill_vals_ratio = [base_ratio] * len(df)
    fig.add_trace(go.Scatter(
        x=pd.concat([df['年份'].astype(str), df['年份'].astype(str)[::-1]]),
        y=pd.concat([pd.Series(fill_vals_ratio), df['整体报录比'][::-1]]),
        fill='toself',
        fillcolor='rgba(196,115,79,0.12)',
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
            marker=dict(size=14, color=COLOR_TERRACOTTA),
            line=dict(width=3, color=COLOR_TERRACOTTA),
            text=[f'{v:.2f}' for v in df['整体报录比']],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_TERRACOTTA, family=FONT_FAMILY),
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
        fillcolor='rgba(139,154,123,0.12)',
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
            marker=dict(size=14, color=COLOR_SAGE),
            line=dict(width=3, color=COLOR_SAGE),
            text=[f'{v:.1f}%' for v in df['录取率_pct']],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_SAGE, family=FONT_FAMILY),
            hovertemplate='<b>%{x}年</b><br>录取率: %{y:.2f}%<extra></extra>'
        ),
        row=2, col=1
    )

    fig.update_layout(
        title=dict(
            text='<b>考研报录比与录取率变化趋势</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2022–2025 · 竞争激烈程度持续缓解</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        hovermode='x unified',
        width=1000, height=700
    )

    fig.update_yaxes(title_text='报录比 (N:1)', row=1, col=1, title_font=dict(size=12, family=FONT_FAMILY),
                     range=[df['整体报录比'].min()-0.5, df['整体报录比'].max()+0.5],
                     gridcolor='rgba(59,47,47,0.06)')
    fig.update_yaxes(title_text='录取率 (%)', row=2, col=1, title_font=dict(size=12, family=FONT_FAMILY),
                     range=[df['录取率_pct'].min()-3, df['录取率_pct'].max()+3],
                     gridcolor='rgba(59,47,47,0.06)')
    fig.update_xaxes(title_text='年份', row=1, col=1, title_font=dict(size=12, family=FONT_FAMILY),
                     gridcolor='rgba(59,47,47,0.06)')
    fig.update_xaxes(title_text='年份', row=2, col=1, title_font=dict(size=12, family=FONT_FAMILY),
                     gridcolor='rgba(59,47,47,0.06)')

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

    fig.add_trace(go.Scatter(
        name='学术学位硕士',
        x=df['年份'].astype(str),
        y=df['学术学位硕士_万'],
        mode='lines+markers+text',
        marker=dict(size=12, color=COLOR_TERRACOTTA),
        line=dict(width=3, color=COLOR_TERRACOTTA),
        text=[f'{v}万' for v in df['学术学位硕士_万']],
        textposition='bottom center',
        textfont=dict(size=11, color=COLOR_TERRACOTTA, family=FONT_FAMILY),
        fill='tozeroy',
        fillcolor='rgba(196,115,79,0.08)',
        hovertemplate='<b>%{x}年</b><br>学术学位: %{y}万<extra></extra>'
    ), secondary_y=False)

    fig.add_trace(go.Scatter(
        name='专业学位硕士',
        x=df['年份'].astype(str),
        y=df['专业学位硕士_万'],
        mode='lines+markers+text',
        marker=dict(size=12, color=COLOR_AMBER),
        line=dict(width=3, color=COLOR_AMBER),
        text=[f'{v}万' for v in df['专业学位硕士_万']],
        textposition='top center',
        textfont=dict(size=11, color=COLOR_AMBER, family=FONT_FAMILY),
        fill='tozeroy',
        fillcolor='rgba(212,148,58,0.08)',
        hovertemplate='<b>%{x}年</b><br>专业学位: %{y}万<extra></extra>'
    ), secondary_y=False)

    fig.add_trace(go.Scatter(
        name='专硕占比(%)',
        x=df['年份'].astype(str),
        y=df['专硕占比_pct'],
        mode='lines+markers+text',
        marker=dict(size=14, color=COLOR_RUST, symbol='diamond'),
        line=dict(width=2.5, color=COLOR_RUST, dash='dot'),
        text=[f'{v:.1f}%' for v in df['专硕占比_pct']],
        textposition='top center',
        textfont=dict(size=13, color=COLOR_RUST, family=FONT_FAMILY),
        hovertemplate='<b>%{x}年</b><br>专硕占比: %{y:.1f}%<extra></extra>'
    ), secondary_y=True)

    fig.update_layout(
        title=dict(
            text='<b>学硕与专硕招生趋势及专硕占比变化</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2022–2025 · 专硕占比持续攀升至67.9%</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(title='年份', title_font=dict(size=13), tickfont=dict(size=12),
                   gridcolor='rgba(59,47,47,0.06)'),
        yaxis=dict(title='招生人数(万)', title_font=dict(size=13), tickfont=dict(size=11),
                   range=[0, 130], gridcolor='rgba(59,47,47,0.06)'),
        yaxis2=dict(title='专硕占比(%)', title_font=dict(size=13, color=COLOR_RUST),
                   tickfont=dict(size=11), range=[50, 80], gridcolor='rgba(59,47,47,0.03)'),
        legend=dict(x=0.02, y=0.98, font=dict(size=11, family=FONT_FAMILY),
                    bgcolor='rgba(245,240,232,0.8)', bordercolor=COLOR_PARCHMENT,
                    orientation='h'),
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
