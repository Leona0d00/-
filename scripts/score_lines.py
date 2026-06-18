#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本: 考研国家分数线可视化 (2022-2025)
作者: 王传康
日期: 2026-06-18
功能: 生成2张交互式图表，分析国家线变化趋势
  图表4: 各学科门类国家线热力图 (Heatmap)
  图表5: 2022 vs 2025 各学科分数线雷达图对比
数据来源: 教育部研招网(yz.chsi.com.cn)历年《初试成绩基本要求》
风格: 暖色活版印刷 (赤陶 · 琥珀 · 铁锈红 · 骨白底)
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

pio.templates.default = 'plotly_white'

BASE_DIR = Path(r"C:\Users\leonado\Desktop\数据可视化期末作业")
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "结果文档"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 暖色活版印刷配色
COLOR_TERRACOTTA = '#C4734F'
COLOR_AMBER = '#D4943A'
COLOR_RUST = '#A0523C'
COLOR_SAGE = '#8B9A7B'
COLOR_INK = '#3B2F2F'
COLOR_INK_LIGHT = '#6B5B5B'
COLOR_BONE = '#F5F0E8'
COLOR_CREAM = '#FBF7F0'

FONT_FAMILY = "'EB Garamond', 'Noto Serif SC', Georgia, serif"


# ============================================================
# 图表4: 各学科门类国家线热力图
# ============================================================
def chart4_heatmap():
    """热力图: X轴=年份, Y轴=学科门类, 颜色=A类总分"""
    df = pd.read_csv(DATA_DIR / "国家线_各学科逐年趋势.csv", encoding='utf-8-sig')

    avg_scores = df.groupby('学科门类')['A类总分'].mean().sort_values(ascending=False)
    sorted_disciplines = avg_scores.index.tolist()

    pivot = df.pivot_table(values='A类总分', index='学科门类', columns='年份', aggfunc='mean')
    pivot = pivot.reindex(sorted_disciplines)

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[str(y) for y in pivot.columns],
        y=pivot.index.tolist(),
        colorscale=[
            [0, COLOR_CREAM],
            [0.4, COLOR_AMBER],
            [1, COLOR_RUST]
        ],
        zmin=240, zmax=370,
        text=[[f'{v}' for v in row] for row in pivot.values],
        texttemplate='%{text}',
        textfont=dict(size=13, color=COLOR_INK, family=FONT_FAMILY),
        hovertemplate='<b>%{y}</b><br>年份: %{x}年<br>A类总分: %{z}分<extra></extra>',
        colorbar=dict(
            title=dict(text='A类总分', font=dict(size=12, family=FONT_FAMILY)),
            tickfont=dict(size=11, family=FONT_FAMILY)
        )
    ))

    fig.update_layout(
        title=dict(
            text='<b>各学科门类考研国家线(A类)热力图</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2022–2025 · 暖色梯度表示分数线高低</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(title='年份', title_font=dict(size=13, family=FONT_FAMILY),
                   tickfont=dict(size=12), side='top'),
        yaxis=dict(title='学科门类', title_font=dict(size=13, family=FONT_FAMILY),
                   tickfont=dict(size=11)),
        width=1000, height=650
    )

    outpath_html = OUTPUT_DIR / "国家线_学科热力图.html"
    outpath_png = OUTPUT_DIR / "国家线_学科热力图.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=750, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return pivot


# ============================================================
# 图表5: 各学科分数线雷达图 (2022 vs 2025)
# ============================================================
def chart5_radar():
    """雷达图对比2022年和2025年各学科A类总分"""
    df = pd.read_csv(DATA_DIR / "国家线_各学科逐年趋势.csv", encoding='utf-8-sig')

    main_disciplines = [
        '哲学', '经济学', '法学', '教育学(不含体育学)', '文学',
        '历史学', '理学', '工学(不含工学照顾专业)', '农学', '管理学', '艺术学'
    ]
    df_filtered = df[df['学科门类'].isin(main_disciplines)]
    df_2022 = df_filtered[df_filtered['年份'] == 2022].set_index('学科门类')
    df_2025 = df_filtered[df_filtered['年份'] == 2025].set_index('学科门类')
    disciplines = [d for d in main_disciplines if d in df_2022.index and d in df_2025.index]

    fig = go.Figure()

    values_2022 = [df_2022.loc[d, 'A类总分'] for d in disciplines]
    fig.add_trace(go.Scatterpolar(
        r=values_2022 + [values_2022[0]],
        theta=disciplines + [disciplines[0]],
        name='2022年',
        fill='toself',
        fillcolor='rgba(196,115,79,0.15)',
        line=dict(color=COLOR_TERRACOTTA, width=2.5),
        marker=dict(size=6, color=COLOR_TERRACOTTA),
        hovertemplate='<b>%{theta}</b><br>2022年: %{r}分<extra></extra>'
    ))

    values_2025 = [df_2025.loc[d, 'A类总分'] for d in disciplines]
    fig.add_trace(go.Scatterpolar(
        r=values_2025 + [values_2025[0]],
        theta=disciplines + [disciplines[0]],
        name='2025年',
        fill='toself',
        fillcolor='rgba(160,82,60,0.15)',
        line=dict(color=COLOR_RUST, width=2.5),
        marker=dict(size=6, color=COLOR_RUST),
        hovertemplate='<b>%{theta}</b><br>2025年: %{r}分<extra></extra>'
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(range=[220, 380], tickfont=dict(size=10, family=FONT_FAMILY),
                            ticks='outside', tickvals=[240, 260, 280, 300, 320, 340, 360],
                            gridcolor='rgba(59,47,47,0.1)'),
            angularaxis=dict(tickfont=dict(size=11, family=FONT_FAMILY),
                             gridcolor='rgba(59,47,47,0.08)'),
            bgcolor='rgba(245,240,232,0.3)'
        ),
        title=dict(
            text='<b>2022 vs 2025 各学科考研国家线(A类)雷达图对比</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">11个主要学科 · 2025年分数线普遍下移</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        paper_bgcolor='rgba(0,0,0,0)',
        legend=dict(x=0.02, y=0.98, font=dict(size=12, family=FONT_FAMILY),
                    bgcolor='rgba(245,240,232,0.8)', bordercolor='#EDE4D3'),
        width=900, height=700
    )

    outpath_html = OUTPUT_DIR / "国家线_雷达图对比.html"
    outpath_png = OUTPUT_DIR / "国家线_雷达图对比.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1000, height=800, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return fig


if __name__ == "__main__":
    print("=" * 60)
    print("📊 考研国家分数线可视化 — 图表生成中...")
    print("=" * 60)

    print("\n[1/2] 各学科国家线热力图")
    chart4_heatmap()

    print("\n[2/2] 2022 vs 2025 雷达图对比")
    chart5_radar()

    print("\n" + "=" * 60)
    print("✅ 国家线2张图表已全部生成, 保存至 结果文档/ 目录")
    print("=" * 60)
