#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本: 考研报名人数趋势预测 (线性回归模型)
作者: 王传康
日期: 2026-06-18
功能: 使用sklearn线性回归预测2026-2027年考研报名人数
  图表9: 历史趋势 + 预测曲线 + 置信区间
数据来源: 教育部历年统计数据
风格: 暖色活版印刷 (赤陶 · 琥珀 · 鼠尾草绿 · 骨白底)
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import plotly.graph_objects as go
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

FONT_FAMILY = "'EB Garamond', 'Noto Serif SC', Georgia, serif"


def predict_and_visualize():
    """线性回归预测 + 可视化"""
    df = pd.read_csv(DATA_DIR / "全国考研报名人数.csv", encoding='utf-8-sig')

    X = df[['年份']].values.astype(float)
    y = df['报名人数_万'].values

    model = LinearRegression()
    model.fit(X, y)

    future_years = np.array([[2026], [2027]])
    predictions = model.predict(future_years)

    y_pred_hist = model.predict(X)
    residuals = y - y_pred_hist
    residual_std = np.std(residuals, ddof=1)

    print(f"\n📈 线性回归模型信息:")
    print(f"   斜率 (系数): {model.coef_[0]:.2f}")
    print(f"   截距: {model.intercept_:.2f}")
    print(f"   方程: y = {model.intercept_:.2f} + {model.coef_[0]:.2f} * 年份")
    print(f"   残差标准差: {residual_std:.2f}")
    print(f"   2026年预测: {predictions[0]:.1f} 万 (置信区间: ±{residual_std*1.96:.1f})")
    print(f"   2027年预测: {predictions[1]:.1f} 万 (置信区间: ±{residual_std*1.96:.1f})")

    fig = go.Figure()

    # 历史实际值
    fig.add_trace(go.Scatter(
        x=df['年份'].tolist(),
        y=df['报名人数_万'].tolist(),
        mode='lines+markers',
        name='历史数据',
        marker=dict(size=14, color=COLOR_TERRACOTTA, symbol='circle'),
        line=dict(width=3.5, color=COLOR_TERRACOTTA),
        hovertemplate='<b>%{x}年</b><br>实际报名: %{y}万<extra></extra>'
    ))

    # 模型拟合线
    all_years_fit = np.linspace(2022, 2027, 100).reshape(-1, 1)
    fit_values = model.predict(all_years_fit)

    fig.add_trace(go.Scatter(
        x=all_years_fit.flatten().tolist(),
        y=fit_values.tolist(),
        mode='lines',
        name='线性拟合',
        line=dict(width=2, color=COLOR_AMBER, dash='dash'),
        hovertemplate='<b>%{x:.0f}年</b><br>拟合值: %{y:.1f}万<extra></extra>'
    ))

    # 预测值标记
    fig.add_trace(go.Scatter(
        x=[2026, 2027],
        y=predictions.tolist(),
        mode='markers+text',
        name='预测值',
        marker=dict(size=18, color=COLOR_RUST, symbol='star', line=dict(color='white', width=2)),
        text=[f'{p:.0f}万' for p in predictions],
        textposition='top center',
        textfont=dict(size=15, color=COLOR_RUST, family=FONT_FAMILY),
        hovertemplate='<b>%{x}年(预测)</b><br>预计: %{y:.1f}万<extra></extra>'
    ))

    # 95% 置信区间
    upper_bound = fit_values[-6:] + 1.96 * residual_std
    lower_bound = fit_values[-6:] - 1.96 * residual_std

    fig.add_trace(go.Scatter(
        x=[2026, 2027, 2027, 2026, 2026],
        y=[float(lower_bound[0]), float(lower_bound[-1]),
           float(upper_bound[-1]), float(upper_bound[0]), float(lower_bound[0])],
        mode='lines',
        fill='toself',
        fillcolor='rgba(196,115,79,0.12)',
        line=dict(color='rgba(196,115,79,0.3)', width=1),
        name='95%置信区间',
        hoverinfo='skip'
    ))

    # 垂直分割线
    fig.add_vline(
        x=2025.5, line_width=1.5, line_dash='dot',
        line_color=COLOR_INK_LIGHT,
        annotation_text='← 历史 | 预测 →',
        annotation_position='top',
        annotation_font=dict(size=11, color=COLOR_INK_LIGHT, family=FONT_FAMILY)
    )

    # 逐年变化率注释
    for i in range(len(df)):
        if i > 0:
            change = df.iloc[i]['增长率_pct']
            color = COLOR_RUST if change < 0 else COLOR_SAGE
            sign = '↓' if change < 0 else '↑'
            fig.add_annotation(
                x=int(df.iloc[i]['年份']),
                y=float(df.iloc[i]['报名人数_万']),
                text=f'{sign}{abs(change):.1f}%',
                showarrow=True, arrowhead=1,
                ax=0, ay=-35,
                font=dict(size=10, color=color, family=FONT_FAMILY),
                arrowcolor=color
            )

    fig.update_layout(
        title=dict(
            text='<b>考研报名人数趋势预测 (线性回归模型 · 2026-2027)</b><br>'
                 '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">历史数据拟合 + 95%置信区间预测</span>',
            font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'
        ),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(title='年份', title_font=dict(size=13, family=FONT_FAMILY),
                   tickfont=dict(size=12), tickvals=[2022, 2023, 2024, 2025, 2026, 2027],
                   range=[2021.5, 2027.5], gridcolor='rgba(59,47,47,0.06)'),
        yaxis=dict(title='报名人数(万)', title_font=dict(size=13, family=FONT_FAMILY),
                   tickfont=dict(size=11), range=[300, 520], gridcolor='rgba(59,47,47,0.06)'),
        legend=dict(x=0.02, y=0.98, font=dict(size=12, family=FONT_FAMILY),
                    bgcolor='rgba(245,240,232,0.8)', bordercolor='#EDE4D3',
                    orientation='h'),
        hovermode='x',
        width=1000, height=600
    )

    outpath_html = OUTPUT_DIR / "趋势预测_报名人数.html"
    outpath_png = OUTPUT_DIR / "趋势预测_报名人数.png"
    fig.write_html(outpath_html)
    fig.write_image(outpath_png, width=1200, height=700, scale=2)
    print(f"\n✅ 已保存: {outpath_html.name} + PNG")
    return fig


if __name__ == "__main__":
    print("=" * 60)
    print("📊 考研报名人数趋势预测 — 模型训练与可视化")
    print("=" * 60)
    predict_and_visualize()
    print("\n" + "=" * 60)
    print("✅ 趋势预测图表已生成, 保存至 结果文档/ 目录")
    print("=" * 60)
