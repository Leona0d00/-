#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本: 省份考研报名数据 & 985高校招生可视化 (2022-2025)
作者: 王传康
日期: 2026-06-18
功能: 生成3张交互式图表
  图表6: 各省考研报名人数中国地图 (Choropleth)
  图表7: 985高校招生规模排行榜 (横向棒棒糖图)
  图表8: 985高校推免与统考结构变化 (堆叠柱状图)
数据来源: 各省教育考试院、985高校研究生院官网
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

BASE_DIR = Path(r"C:\Users\leonado\Desktop\数据可视化数据")
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "结果文档"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COLOR_BLUE = '#2B5C8F'
COLOR_GOLD = '#C4A45A'
COLOR_RED = '#C44E52'
COLOR_GREEN = '#4C9F70'
COLOR_ORANGE = '#E67E22'


# ============================================================
# 图表6: 各省考研报名人数中国地图 (Scattergeo 气泡地图)
# ============================================================
def chart6_province_map():
    """中国Scattergeo气泡地图: 用气泡大小和颜色表示报名人数"""
    df = pd.read_csv(DATA_DIR / "各省考研报名人数_长格式.csv", encoding='utf-8-sig')

    # 省份省会/中心坐标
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

    # 添加坐标列
    df['lat'] = df['省份'].map(lambda x: province_coords.get(x, (None, None))[0] if x in province_coords else None)
    df['lon'] = df['省份'].map(lambda x: province_coords.get(x, (None, None))[1] if x in province_coords else None)
    df_map = df.dropna(subset=['lat', 'lon']).copy()

    # 获取2025年数据作为默认展示
    df_2025 = df_map[df_map['年份'] == 2025].copy()
    years = sorted(df_map['年份'].unique())

    # 构建各年份帧
    frames = []
    for yr in years:
        df_yr = df_map[df_map['年份'] == yr].copy()
        frames.append(go.Frame(
            data=[go.Scattergeo(
                lon=df_yr['lon'], lat=df_yr['lat'],
                mode='markers+text',
                text=df_yr['省份'],
                textposition='top center',
                textfont=dict(size=10, color='#333', family='Microsoft YaHei'),
                marker=dict(
                    size=df_yr['报名人数_万'] * 1.2 + 8,
                    color=df_yr['报名人数_万'],
                    colorscale=[
                        [0, '#E3F2FD'], [0.3, '#90CAF9'],
                        [0.6, '#42A5F5'], [0.8, '#1E88E5'],
                        [1, '#0D47A1']
                    ],
                    cmin=0, cmax=45,
                    showscale=True,
                    colorbar=dict(
                        title=dict(text='报名人数(万)', font=dict(size=12)),
                        tickfont=dict(size=11)
                    ),
                    line=dict(color='white', width=1)
                ),
                hovertemplate='<b>%{text}</b><br>报名人数: %{marker.color:.1f}万<extra></extra>'
            )],
            name=str(yr)
        ))

    # 初始显示2025年帧
    fig = go.Figure(
        data=[go.Scattergeo(
            lon=df_2025['lon'], lat=df_2025['lat'],
            mode='markers+text',
            text=df_2025['省份'],
            textposition='top center',
            textfont=dict(size=10, color='#333', family='Microsoft YaHei'),
            marker=dict(
                size=df_2025['报名人数_万'] * 1.2 + 8,
                color=df_2025['报名人数_万'],
                colorscale=[
                    [0, '#E3F2FD'], [0.3, '#90CAF9'],
                    [0.6, '#42A5F5'], [0.8, '#1E88E5'],
                    [1, '#0D47A1']
                ],
                cmin=0, cmax=45,
                showscale=True,
                colorbar=dict(
                    title=dict(text='报名人数(万)', font=dict(size=12)),
                    tickfont=dict(size=11)
                ),
                line=dict(color='white', width=1)
            ),
            hovertemplate='<b>%{text}</b><br>报名人数: %{marker.color:.1f}万<extra></extra>'
        )],
        frames=frames
    )

    # 年份切换滑块
    steps = []
    for i, yr in enumerate(years):
        steps.append(dict(
            args=[[str(yr)], dict(frame=dict(duration=500, redraw=True),
                                   mode='immediate',
                                   transition=dict(duration=300))],
            label=str(yr), method='animate'
        ))

    fig.update_layout(
        title=dict(
            text='<b>2022-2025年各省考研报名人数分布图</b>',
            font=dict(size=18, color=COLOR_BLUE), x=0.5
        ),
        geo=dict(
            scope='asia',
            showframe=False,
            showcoastlines=True,
            coastlinecolor='#ccc',
            projection_type='mercator',
            lonaxis=dict(range=[75, 140]),
            lataxis=dict(range=[17, 55]),
            showcountries=True,
            countrycolor='#ddd',
            bgcolor='rgba(255,255,255,0.95)',
            showland=True,
            landcolor='#fafafa'
        ),
        updatemenus=[dict(
            type='buttons', showactive=False,
            y=0, x=0.05, xanchor='right', yanchor='top',
            buttons=[
                dict(label='▶ 播放', method='animate',
                     args=[None, dict(frame=dict(duration=800, redraw=True),
                                       fromcurrent=True,
                                       transition=dict(duration=400))]),
                dict(label='⏸ 暂停', method='animate',
                     args=[[None], dict(frame=dict(duration=0, redraw=True),
                                         mode='immediate')])
            ]
        )],
        sliders=[dict(
            currentvalue=dict(prefix='年份: ', font=dict(size=14)),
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

    # 取2025年数据, 按招生人数排序
    df_2025 = df[df['年份'] == 2025].sort_values('总招生人数', ascending=True)

    fig = go.Figure()

    # 棒棒糖的"棒" (水平线)
    for i, row in df_2025.iterrows():
        fig.add_trace(go.Scatter(
            x=[0, row['总招生人数']],
            y=[row['高校'], row['高校']],
            mode='lines',
            line=dict(color='#B0BEC5', width=1.5),
            showlegend=False,
            hoverinfo='skip'
        ))

    # 棒棒糖的"糖" (圆形标记)
    fig.add_trace(go.Scatter(
        x=df_2025['总招生人数'].values,
        y=df_2025['高校'].values,
        mode='markers+text',
        name='招生人数',
        marker=dict(
            size=df_2025['总招生人数'].values / 80 + 6,  # 气泡大小按招生规模缩放
            color=COLOR_BLUE,
            line=dict(color='white', width=1.5)
        ),
        text=[f'{v}人' for v in df_2025['总招生人数'].values],
        textposition='middle right',
        textfont=dict(size=11, color='#333'),
        hovertemplate='<b>%{y}</b><br>招生总人数: %{x}人<extra></extra>'
    ))

    fig.update_layout(
        title=dict(
            text='<b>2025年985高校硕士招生规模排行榜</b>',
            font=dict(size=18, color=COLOR_BLUE), x=0.5
        ),
        xaxis=dict(
            title='硕士招生总人数(人)',
            title_font=dict(size=13),
            tickfont=dict(size=11),
            gridcolor='#f0f0f0'
        ),
        yaxis=dict(
            title='',
            tickfont=dict(size=10),
            automargin=True
        ),
        showlegend=False,
        width=1000, height=900,
        margin=dict(l=140, r=80, t=60, b=40)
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

    # 按年份汇总所有985高校
    yearly = df.groupby('年份').agg({
        '总招生人数': 'sum',
        '推免占比_pct': 'mean'
    }).reset_index()

    # 计算推免和统考人数
    yearly['推免人数'] = yearly['总招生人数'] * yearly['推免占比_pct'] / 100
    yearly['统考人数'] = yearly['总招生人数'] - yearly['推免人数']

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 堆叠柱状图
    fig.add_trace(
        go.Bar(
            name='统考名额',
            x=yearly['年份'].astype(str),
            y=yearly['统考人数'],
            marker_color=COLOR_GREEN,
            text=[f'{v:.0f}人' for v in yearly['统考人数']],
            textposition='inside',
            textfont=dict(size=11, color='white'),
            hovertemplate='<b>%{x}年</b><br>统考名额: %{y:.0f}人<extra></extra>'
        ),
        secondary_y=False
    )

    fig.add_trace(
        go.Bar(
            name='推免名额',
            x=yearly['年份'].astype(str),
            y=yearly['推免人数'],
            marker_color=COLOR_ORANGE,
            text=[f'{v:.0f}人' for v in yearly['推免人数']],
            textposition='inside',
            textfont=dict(size=11, color='white'),
            hovertemplate='<b>%{x}年</b><br>推免名额: %{y:.0f}人<extra></extra>'
        ),
        secondary_y=False
    )

    # 推免占比折线
    fig.add_trace(
        go.Scatter(
            name='推免占比(%)',
            x=yearly['年份'].astype(str),
            y=yearly['推免占比_pct'],
            mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_RED, symbol='diamond'),
            line=dict(width=3, color=COLOR_RED, dash='dash'),
            text=[f'{v:.1f}%' for v in yearly['推免占比_pct']],
            textposition='top center',
            textfont=dict(size=13, color=COLOR_RED),
            hovertemplate='<b>%{x}年</b><br>推免占比: %{y:.1f}%<extra></extra>'
        ),
        secondary_y=True
    )

    fig.update_layout(
        barmode='stack',
        title=dict(
            text='<b>2022-2025年985高校推免与统考名额结构变化</b>',
            font=dict(size=18, color=COLOR_BLUE), x=0.5
        ),
        xaxis=dict(title='年份', title_font=dict(size=13), tickfont=dict(size=12)),
        yaxis=dict(
            title='招生人数(人)',
            title_font=dict(size=12),
            tickfont=dict(size=11),
            range=[0, yearly['总招生人数'].max() * 1.2]
        ),
        yaxis2=dict(
            title='推免占比(%)',
            title_font=dict(size=12, color=COLOR_RED),
            tickfont=dict(size=11),
            range=[20, 60]
        ),
        legend=dict(x=0.02, y=0.98, font=dict(size=11)),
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
