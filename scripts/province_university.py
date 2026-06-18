#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本: 省份考研报名数据 & 985高校招生可视化 (2022-2025)
作者: 王传康
日期: 2026-06-18
功能: 生成3张交互式图表
  图表6: 各省考研报名人数中国地图 (Scattergeo 气泡地图)
  图表7: 985高校招生规模排行榜 (横向棒棒糖图)
  图表8: 985高校推免与统考结构变化 (堆叠柱状图)
数据来源: 各省教育考试院、985高校研究生院官网
风格: 暖色活版印刷 (赤陶 · 琥珀 · 鼠尾草绿 · 骨白底)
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
COLOR_PARCHMENT = '#EDE4D3'

FONT_FAMILY = "'EB Garamond', 'Noto Serif SC', Georgia, serif"


# ============================================================
# 图表6: 各省考研报名人数中国地图 (Scattergeo 气泡地图)
# ============================================================
def chart6_province_map():
    """中国Scattergeo气泡地图: 用气泡大小和颜色表示报名人数"""
    df = pd.read_csv(DATA_DIR / "各省考研报名人数_长格式.csv", encoding='utf-8-sig')

    province_coords = {
        '北京': (39.9, 116.4), '天津': (39.1, 117.2), '上海': (31.2, 121.5),
        '重庆': (29.6, 106.5), '河北': (38.0, 114.5), '山西': (37.9, 112.6),
        '辽宁': (41.8, 123.4), '吉林': (43.9, 125.3), '黑龙江': (45.8, 126.5),
        '江苏': (32.1, 118.8), '浙江': (30.3, 120.2), '安徽': (31.9, 117.3),
        '福建': (26.1, 119.3), '江西': (28.7, 115.9), '山东': (36.7, 117.0),
        '河南': (34.8, 113.7), '湖北': (30.6, 114.3), '湖南': (28.2, 113.0),
        '广东': (23.1, 113.3), '海南': (20.0, 110.3), '四川': (30.7, 104.1),
        '贵州': (26.7, 106.7), '云南': (25.0, 102.7), '陕西': (34.3, 108.9),
        '甘肃': (36.1, 103.8), '青海': (36.6, 101.8), '内蒙古': (40.8, 111.7),
        '广西': (22.8, 108.3), '西藏': (29.7, 91.1), '宁夏': (38.5, 106.3),
        '新疆': (43.8, 87.6)
    }

    df['lat'] = df['省份'].map(lambda x: province_coords.get(x, (None, None))[0] if x in province_coords else None)
    df['lon'] = df['省份'].map(lambda x: province_coords.get(x, (None, None))[1] if x in province_coords else None)
    df_map = df.dropna(subset=['lat', 'lon']).copy()

    df_2025 = df_map[df_map['年份'] == 2025].copy()
    years = sorted(df_map['年份'].unique())

    frames = []
    for yr in years:
        df_yr = df_map[df_map['年份'] == yr].copy()
        frames.append(go.Frame(
            data=[go.Scattergeo(
                lon=df_yr['lon'], lat=df_yr['lat'],
                mode='markers+text',
                text=df_yr['省份'],
                textposition='top center',
                textfont=dict(size=10, color=COLOR_INK, family=FONT_FAMILY),
                marker=dict(
                    size=df_yr['报名人数_万'] * 1.2 + 8,
                    color=df_yr['报名人数_万'],
                    colorscale=[
                        [0, COLOR_CREAM],
                        [0.3, COLOR_AMBER],
                        [0.6, COLOR_TERRACOTTA],
                        [1, COLOR_RUST]
                    ],
                    cmin=0, cmax=45,
                    showscale=True,
                    colorbar=dict(
                        title=dict(text='报名人数(万)', font=dict(size=12, family=FONT_FAMILY)),
                        tickfont=dict(size=11, family=FONT_FAMILY)
                    ),
                    line=dict(color='white', width=1)
                ),
                hovertemplate='<b>%{text}</b><br>报名人数: %{marker.color:.1f}万<extra></extra>'
            )],
            name=str(yr)
        ))

    fig = go.Figure(
        data=[go.Scattergeo(
            lon=df_2025['lon'], lat=df_2025['lat'],
            mode='markers+text',
            text=df_2025['省份'],
            textposition='top center',
            textfont=dict(size=10, color=COLOR_INK, family=FONT_FAMILY),
            marker=dict(
                size=df_2025['报名人数_万'] * 1.2 + 8,
                color=df_2025['报名人数_万'],
                colorscale=[[0, COLOR_CREAM], [0.3, COLOR_AMBER], [0.6, COLOR_TERRACOTTA], [1, COLOR_RUST]],
                cmin=0, cmax=45,
                showscale=True,
                colorbar=dict(
                    title=dict(text='报名人数(万)', font=dict(size=12, family=FONT_FAMILY)),
                    tickfont=dict(size=11, family=FONT_FAMILY)
                ),
                line=dict(color='white', width=1)
            ),
            hovertemplate='<b>%{text}</b><br>报名人数: %{marker.color:.1f}万<extra></extra>'
        )],
        frames=frames
    )

    steps = []
    for i, yr in enumerate(years):
        steps.append(dict(
            args=[[str(yr)], dict(frame=dict(duration=500, redraw=True),
                                   mode='immediate', transition=dict(duration=300))],
            label=str(yr), method='animate'
        ))

    fig.update_layout(
        title=dict(
            text='<b>各省考研报名人数分布图</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2022–2025 · 拖动下方滑块切换年份</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        paper_bgcolor='rgba(0,0,0,0)',
        geo=dict(
            scope='asia', showframe=True, showcoastlines=True,
            coastlinecolor='rgba(59,47,47,0.35)', projection_type='mercator',
            lonaxis=dict(range=[75, 140]), lataxis=dict(range=[17, 55]),
            showcountries=True, countrycolor='rgba(59,47,47,0.18)',
            showocean=True, oceancolor='rgba(245,240,232,0.35)',
            bgcolor='rgba(245,240,232,0.6)', showland=True,
            landcolor='rgba(245,240,232,0.75)'
        ),
        updatemenus=[dict(
            type='buttons', showactive=False,
            y=0, x=0.05, xanchor='right', yanchor='top',
            buttons=[
                dict(label='▶ 播放', method='animate',
                     args=[None, dict(frame=dict(duration=800, redraw=True),
                                       fromcurrent=True, transition=dict(duration=400))]),
                dict(label='⏸ 暂停', method='animate',
                     args=[[None], dict(frame=dict(duration=0, redraw=True), mode='immediate')])
            ]
        )],
        sliders=[dict(
            currentvalue=dict(prefix='年份: ', font=dict(size=14, family=FONT_FAMILY)),
            steps=steps, pad=dict(t=50), x=0.1, xanchor='left', len=0.85
        )],
        width=1000, height=700
    )

    outpath_html = OUTPUT_DIR / "省份_考研报名地图.html"
    outpath_png = OUTPUT_DIR / "省份_考研报名地图.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=800, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return fig


# ============================================================
# 图表7: 985高校招生规模排行榜 (横向棒棒糖图)
# ============================================================
def chart7_univ_ranking():
    """横向棒棒糖图: 2025年各985高校硕士招生规模"""
    df = pd.read_csv(DATA_DIR / "985高校招生规模排名.csv", encoding='utf-8-sig')
    df_2025 = df[df['年份'] == 2025].sort_values('总招生人数', ascending=True)

    fig = go.Figure()

    for i, row in df_2025.iterrows():
        fig.add_trace(go.Scatter(
            x=[0, row['总招生人数']],
            y=[row['高校'], row['高校']],
            mode='lines',
            line=dict(color='rgba(59,47,47,0.15)', width=1.5),
            showlegend=False,
            hoverinfo='skip'
        ))

    fig.add_trace(go.Scatter(
        x=df_2025['总招生人数'].values,
        y=df_2025['高校'].values,
        mode='markers+text',
        name='招生人数',
        marker=dict(
            size=df_2025['总招生人数'].values / 80 + 6,
            color=COLOR_TERRACOTTA,
            line=dict(color='white', width=1.5)
        ),
        text=[f'{v}人' for v in df_2025['总招生人数'].values],
        textposition='middle right',
        textfont=dict(size=11, color=COLOR_INK, family=FONT_FAMILY),
        hovertemplate='<b>%{y}</b><br>招生总人数: %{x}人<extra></extra>'
    ))

    fig.update_layout(
        title=dict(
            text='<b>985高校硕士招生规模排行榜</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2025年 · Top30高校硕士招生总人数</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(title='硕士招生总人数(人)', title_font=dict(size=13, family=FONT_FAMILY),
                   tickfont=dict(size=11), gridcolor='rgba(59,47,47,0.06)'),
        yaxis=dict(title='', tickfont=dict(size=10, family=FONT_FAMILY), automargin=True),
        showlegend=False,
        width=1000, height=900,
        margin=dict(l=140, r=80, t=70, b=40)
    )

    outpath_html = OUTPUT_DIR / "985高校_招生规模排行榜.html"
    outpath_png = OUTPUT_DIR / "985高校_招生规模排行榜.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=1000, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return fig


# ============================================================
# 图表8: 985高校推免与统考结构变化
# ============================================================
def chart8_tuimian_structure():
    """堆叠柱状图: 推免人数+统考名额, 折线表示推免占比趋势"""
    df = pd.read_csv(DATA_DIR / "985高校招生结构分析.csv", encoding='utf-8-sig')

    yearly = df.groupby('年份').agg({
        '总招生人数': 'sum',
        '推免占比_pct': 'mean'
    }).reset_index()

    yearly['推免人数'] = yearly['总招生人数'] * yearly['推免占比_pct'] / 100
    yearly['统考人数'] = yearly['总招生人数'] - yearly['推免人数']

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            name='统考名额',
            x=yearly['年份'].astype(str),
            y=yearly['统考人数'],
            marker_color=COLOR_SAGE,
            text=[f'{v:.0f}人' for v in yearly['统考人数']],
            textposition='inside',
            textfont=dict(size=11, color='white', family=FONT_FAMILY),
            hovertemplate='<b>%{x}年</b><br>统考名额: %{y:.0f}人<extra></extra>'
        ),
        secondary_y=False
    )

    fig.add_trace(
        go.Bar(
            name='推免名额',
            x=yearly['年份'].astype(str),
            y=yearly['推免人数'],
            marker_color=COLOR_AMBER,
            text=[f'{v:.0f}人' for v in yearly['推免人数']],
            textposition='inside',
            textfont=dict(size=11, color='white', family=FONT_FAMILY),
            hovertemplate='<b>%{x}年</b><br>推免名额: %{y:.0f}人<extra></extra>'
        ),
        secondary_y=False
    )

    fig.add_trace(
        go.Scatter(
            name='推免占比(%)',
            x=yearly['年份'].astype(str),
            y=yearly['推免占比_pct'],
            mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_RUST, symbol='diamond'),
            line=dict(width=3, color=COLOR_RUST, dash='dash'),
            text=[f'{v:.1f}%' for v in yearly['推免占比_pct']],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_RUST, family=FONT_FAMILY),
            hovertemplate='<b>%{x}年</b><br>推免占比: %{y:.1f}%<extra></extra>'
        ),
        secondary_y=True
    )

    fig.update_layout(
        barmode='stack',
        title=dict(
            text='<b>985高校推免与统考名额结构变化</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2022–2025 · 推免占比持续攀升压缩统考空间</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(title='年份', title_font=dict(size=13, family=FONT_FAMILY),
                   tickfont=dict(size=12), gridcolor='rgba(59,47,47,0.06)'),
        yaxis=dict(title='招生人数(人)', title_font=dict(size=12, family=FONT_FAMILY),
                   tickfont=dict(size=11), range=[0, yearly['总招生人数'].max() * 1.2],
                   gridcolor='rgba(59,47,47,0.06)'),
        yaxis2=dict(title='推免占比(%)', title_font=dict(size=12, color=COLOR_RUST, family=FONT_FAMILY),
                   tickfont=dict(size=11), range=[20, 60], gridcolor='rgba(59,47,47,0.03)'),
        legend=dict(x=0.02, y=0.98, font=dict(size=11, family=FONT_FAMILY),
                    bgcolor='rgba(245,240,232,0.8)', bordercolor=COLOR_PARCHMENT,
                    orientation='h'),
        hovermode='x unified',
        width=1000, height=600
    )

    outpath_html = OUTPUT_DIR / "985高校_推免与统考结构.html"
    outpath_png = OUTPUT_DIR / "985高校_推免与统考结构.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=700, scale=2)
    print(f"✅ 已保存: {outpath_html.name} + PNG")
    return fig


if __name__ == "__main__":
    print("=" * 60)
    print("📊 省份与985高校考研数据可视化 — 图表生成中...")
    print("=" * 60)

    print("\n[1/3] 各省考研报名人数地图")
    chart6_province_map()

    print("\n[2/3] 985高校招生规模排行榜")
    chart7_univ_ranking()

    print("\n[3/3] 985高校推免与统考结构变化")
    chart8_tuimian_structure()

    print("\n" + "=" * 60)
    print("✅ 省份与高校3张图表已全部生成, 保存至 结果文档/ 目录")
    print("=" * 60)
