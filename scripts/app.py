#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Streamlit 交互式 Web 应用: 考研数据可视化分析 (2022-2025)
作者: 王传康
日期: 2026-06-18
功能: 基于Streamlit构建考研数据综合可视化Dashboard
  包含: KPI指标卡片、宏观趋势、国家线分析、省份与高校、趋势预测
运行: streamlit run scripts/app.py
"""

# ==== 【必须在所有 imports 之前】修复 Windows SSL 证书问题 ====
import os, ssl
os.environ['STREAMLIT_GLOBAL_DEVELOPMENT_MODE'] = 'false'
_original_create_default_context = ssl.create_default_context
def _patched_create_default_context(*args, **kwargs):
    try:
        return _original_create_default_context(*args, **kwargs)
    except ssl.SSLError:
        return ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ssl.create_default_context = _patched_create_default_context
# ==== SSL 修复结束 ====

import sys
import io
# 仅在本地终端运行时重定向stdout (Streamlit环境下跳过)
try:
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
except (ValueError, AttributeError):
    pass

from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.linear_model import LinearRegression

# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title="考研数据可视化分析",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 路径与数据载入
# ============================================================
BASE_DIR = Path(r"C:\Users\leonado\Desktop\数据可视化数据")
DATA_DIR = BASE_DIR / "data"

@st.cache_data
def load_all_data():
    """加载所有数据文件"""
    data = {}
    data['registration'] = pd.read_csv(DATA_DIR / "全国考研报名人数.csv", encoding='utf-8-sig')
    data['admission'] = pd.read_csv(DATA_DIR / "全国研究生录取人数.csv", encoding='utf-8-sig')
    data['ratio'] = pd.read_csv(DATA_DIR / "考研报录比.csv", encoding='utf-8-sig')
    data['degree'] = pd.read_csv(DATA_DIR / "学术学位与专业学位招生比例.csv", encoding='utf-8-sig')
    data['score_trend'] = pd.read_csv(DATA_DIR / "国家线_各学科逐年趋势.csv", encoding='utf-8-sig')
    data['province'] = pd.read_csv(DATA_DIR / "各省考研报名人数_长格式.csv", encoding='utf-8-sig')
    data['univ_rank'] = pd.read_csv(DATA_DIR / "985高校招生规模排名.csv", encoding='utf-8-sig')
    data['univ_struct'] = pd.read_csv(DATA_DIR / "985高校招生结构分析.csv", encoding='utf-8-sig')
    return data

data = load_all_data()

# ============================================================
# 配色方案
# ============================================================
COLOR_BLUE = '#2B5C8F'
COLOR_GOLD = '#C4A45A'
COLOR_RED = '#C44E52'
COLOR_GREEN = '#4C9F70'
COLOR_ORANGE = '#E67E22'

# ============================================================
# 侧边栏导航
# ============================================================
st.sidebar.markdown("""
<div style="text-align:center; padding:15px 0;">
    <h2 style="color:#2B5C8F; margin:0;">📊 考研数据可视化</h2>
    <p style="color:#888; font-size:12px;">2022-2025年 · 交互式分析平台</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "📍 导航菜单",
    ["🏠 首页概览", "📈 宏观趋势", "📋 国家分数线", "🗺️ 省份与高校", "🔮 趋势预测"],
    label_visibility="visible"
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="font-size:11px; color:#999; text-align:center;">
    <b>数据来源</b><br>
    教育部 · 研招网 · 国家统计局<br>
    <b>作者</b>: 王传康<br>
    <b>学号</b>: 24211870206
</div>
""", unsafe_allow_html=True)


# ============================================================
# 省份坐标 (用于 Scattergeo 地图)
# ============================================================
PROVINCE_COORDS = {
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


# ============================================================
# 首页概览
# ============================================================
if page == "🏠 首页概览":
    st.title("🏠 考研数据可视化 — 首页概览")
    st.markdown("### 核心问题: **考研热度是否在降温?**")

    # KPI 指标卡片
    st.markdown("---")
    df_reg = data['registration']
    df_ratio = data['ratio']
    df_degree = data['degree']

    col1, col2, col3, col4 = st.columns(4)

    latest_reg = df_reg[df_reg['年份'] == 2025]['报名人数_万'].values[0]
    reg_change = df_reg[df_reg['年份'] == 2025]['增长率_pct'].values[0]

    latest_rate = df_ratio[df_ratio['年份'] == 2025]['录取率_pct'].values[0]
    rate_2022 = df_ratio[df_ratio['年份'] == 2022]['录取率_pct'].values[0]

    latest_zhuan = df_degree[df_degree['年份'] == 2025]['专硕占比_pct'].values[0]

    # 国家线平均变化
    score_df = data['score_trend']
    avg_2022 = score_df[score_df['年份'] == 2022]['A类总分'].mean()
    avg_2025 = score_df[score_df['年份'] == 2025]['A类总分'].mean()
    score_change = avg_2025 - avg_2022

    with col1:
        st.metric(
            label="2025年考研报名人数",
            value=f"{latest_reg:.0f} 万",
            delta=f"{reg_change:+.1f}%",
            delta_color="inverse"
        )
    with col2:
        st.metric(
            label="2025年录取率",
            value=f"{latest_rate:.1f}%",
            delta=f"{latest_rate - rate_2022:+.1f}% vs 2022",
            delta_color="normal"
        )
    with col3:
        st.metric(
            label="专硕占比",
            value=f"{latest_zhuan:.1f}%",
            delta="持续扩大",
            delta_color="off"
        )
    with col4:
        st.metric(
            label="国家线平均变化",
            value=f"{avg_2025:.0f}分",
            delta=f"{score_change:+.1f} vs 2022",
            delta_color="inverse"
        )

    # 快速图表: 报名趋势 + 报录比
    st.markdown("---")
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### 报名人数与录取人数趋势")
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            x=df_reg['年份'].astype(str), y=df_reg['报名人数_万'],
            name='报名人数(万)', marker_color=COLOR_BLUE,
            text=df_reg['报名人数_万'], textposition='outside'
        ))
        fig1.add_trace(go.Scatter(
            x=data['admission']['年份'].astype(str),
            y=data['admission']['硕士录取人数_万'],
            name='硕士录取(万)', mode='lines+markers',
            marker=dict(size=10, color=COLOR_RED),
            line=dict(width=3, color=COLOR_RED),
            yaxis='y2'
        ))
        fig1.update_layout(
            yaxis=dict(title='报名人数(万)', range=[0, 550]),
            yaxis2=dict(title='录取人数(万)', overlaying='y', side='right', range=[100, 135]),
            legend=dict(x=0.02, y=0.98),
            height=350, margin=dict(l=20, r=20, t=10, b=10),
            hovermode='x unified'
        )
        st.plotly_chart(fig1, width='stretch')

    with col_right:
        st.markdown("#### 报录比与录取率变化")
        df_r = data['ratio']
        fig2 = make_subplots(rows=2, cols=1, shared_xaxes=True,
                             subplot_titles=('报录比', '录取率(%)'),
                             vertical_spacing=0.15)
        fig2.add_trace(go.Scatter(
            x=df_r['年份'].astype(str), y=df_r['整体报录比'],
            mode='lines+markers', marker=dict(size=10, color=COLOR_RED),
            line=dict(width=2.5, color=COLOR_RED)
        ), row=1, col=1)
        fig2.add_trace(go.Scatter(
            x=df_r['年份'].astype(str), y=df_r['录取率_pct'],
            mode='lines+markers', marker=dict(size=10, color=COLOR_GREEN),
            line=dict(width=2.5, color=COLOR_GREEN)
        ), row=2, col=1)
        fig2.update_layout(height=350, showlegend=False, margin=dict(l=20, r=20, t=30, b=10))
        st.plotly_chart(fig2, width='stretch')

    st.markdown("---")
    st.info("""
    **💡 关键洞察**: 2025年考研报名人数降至388万(较2023年峰值474万下降18.1%),
    但录取率升至30.95%的历史新高。表面看"降温", 实则竞争压力在结构性转移——
    专硕扩招、推免比例上升、国家线普遍下降, 考研正在经历深层次变革。
    """)


# ============================================================
# 宏观趋势页
# ============================================================
elif page == "📈 宏观趋势":
    st.title("📈 考研宏观趋势分析")
    st.markdown("探讨报名人数、录取率、学位结构的深层变化")

    tab1, tab2, tab3 = st.tabs(["报名与录取", "报录比趋势", "学位结构"])

    with tab1:
        st.markdown("#### 全国考研报名人数与硕士录取人数双轴图")
        df_reg = data['registration']
        df_adm = data['admission']

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(
            x=df_reg['年份'].astype(str), y=df_reg['报名人数_万'],
            name='报名人数(万)', marker_color=COLOR_BLUE,
            text=df_reg['报名人数_万'], textposition='outside',
            textfont=dict(size=14, color=COLOR_BLUE)
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            x=df_adm['年份'].astype(str), y=df_adm['硕士录取人数_万'],
            name='硕士录取(万)', mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_RED),
            line=dict(width=3, color=COLOR_RED),
            text=df_adm['硕士录取人数_万'], textposition='top center',
            textfont=dict(size=14, color=COLOR_RED)
        ), secondary_y=True)
        fig.update_layout(
            title='2022-2025年全国考研报名与录取趋势',
            xaxis_title='年份', yaxis=dict(title='报名人数(万)', range=[0, 550]),
            yaxis2=dict(title='录取人数(万)', range=[100, 135]),
            legend=dict(x=0.02, y=0.98), hovermode='x unified',
            height=500
        )
        st.plotly_chart(fig, width='stretch')

        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("2023年报名峰值", "474万", "较2022年+3.7%")
        with col_b:
            st.metric("2025年报名谷值", "388万", "较2023年-18.1%")

    with tab2:
        st.markdown("#### 报录比与录取率变化")
        df_ratio = data['ratio']

        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                             subplot_titles=('整体报录比(竞争激烈度)', '录取率(%)'),
                             vertical_spacing=0.12)
        fig.add_trace(go.Scatter(
            x=df_ratio['年份'].astype(str), y=df_ratio['整体报录比'],
            mode='lines+markers+text', name='报录比',
            marker=dict(size=14, color=COLOR_RED),
            line=dict(width=3, color=COLOR_RED),
            text=[f'{v:.2f}:1' for v in df_ratio['整体报录比']],
            textposition='top center'
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df_ratio['年份'].astype(str), y=df_ratio['录取率_pct'],
            mode='lines+markers+text', name='录取率',
            marker=dict(size=14, color=COLOR_GREEN),
            line=dict(width=3, color=COLOR_GREEN),
            text=[f'{v:.1f}%' for v in df_ratio['录取率_pct']],
            textposition='top center'
        ), row=2, col=1)
        fig.update_layout(height=500, showlegend=False, hovermode='x unified')
        st.plotly_chart(fig, width='stretch')

    with tab3:
        st.markdown("#### 学术学位与专业学位硕士招生趋势")
        df_deg = data['degree']

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Scatter(
            name='学术学位硕士', x=df_deg['年份'].astype(str),
            y=df_deg['学术学位硕士_万'],
            mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_BLUE),
            line=dict(width=3, color=COLOR_BLUE),
            text=[f'{v}万' for v in df_deg['学术学位硕士_万']],
            textposition='bottom center', textfont=dict(size=11, color=COLOR_BLUE),
            fill='tozeroy', fillcolor='rgba(43,92,143,0.10)'
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            name='专业学位硕士', x=df_deg['年份'].astype(str),
            y=df_deg['专业学位硕士_万'],
            mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_GOLD),
            line=dict(width=3, color=COLOR_GOLD),
            text=[f'{v}万' for v in df_deg['专业学位硕士_万']],
            textposition='top center', textfont=dict(size=11, color=COLOR_GOLD),
            fill='tozeroy', fillcolor='rgba(196,164,90,0.10)'
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            name='专硕占比(%)', x=df_deg['年份'].astype(str),
            y=df_deg['专硕占比_pct'],
            mode='lines+markers+text',
            marker=dict(size=14, color=COLOR_RED, symbol='diamond'),
            line=dict(width=2.5, color=COLOR_RED, dash='dot'),
            text=[f'{v:.1f}%' for v in df_deg['专硕占比_pct']],
            textposition='top center', textfont=dict(size=13, color=COLOR_RED)
        ), secondary_y=True)
        fig.update_layout(
            title='学硕与专硕招生趋势及专硕占比变化',
            xaxis_title='年份',
            yaxis=dict(title='招生人数(万)', range=[0, 130]),
            yaxis2=dict(title='专硕占比(%)', range=[50, 80]),
            legend=dict(x=0.02, y=0.98), hovermode='x unified', height=500
        )
        st.plotly_chart(fig, width='stretch')


# ============================================================
# 国家分数线页
# ============================================================
elif page == "📋 国家分数线":
    st.title("📋 考研国家分数线分析")
    st.markdown("各学科门类A类国家线变化趋势与学科间差异")

    df_score = data['score_trend']

    tab1, tab2 = st.tabs(["热力图分析", "学科对比"])

    with tab1:
        st.markdown("#### 各学科门类 × 年份 国家线热力图")

        avg_scores = df_score.groupby('学科门类')['A类总分'].mean().sort_values(ascending=False)
        sorted_disp = avg_scores.index.tolist()
        pivot = df_score.pivot_table(values='A类总分', index='学科门类', columns='年份', aggfunc='mean')
        pivot = pivot.reindex(sorted_disp)

        fig = go.Figure(data=go.Heatmap(
            z=pivot.values,
            x=[str(y) for y in pivot.columns],
            y=pivot.index.tolist(),
            colorscale=[
                [0, '#E8F5E9'], [0.25, '#FFF9C4'], [0.5, '#FFE0B2'],
                [0.75, '#FFAB91'], [1, '#C62828']
            ],
            zmin=240, zmax=370,
            text=[[f'{v}' for v in row] for row in pivot.values],
            texttemplate='%{text}',
            textfont=dict(size=13, color='#333'),
            colorbar=dict(title='A类总分', tickfont=dict(size=11))
        ))
        fig.update_layout(
            xaxis=dict(title='年份', side='top'),
            yaxis=dict(title='学科门类'),
            height=550
        )
        st.plotly_chart(fig, width='stretch')

    with tab2:
        st.markdown("#### 学科选择对比")
        available_disciplines = sorted(df_score['学科门类'].unique())
        selected_disciplines = st.multiselect(
            "选择要对比的学科 (建议3-5个)",
            available_disciplines,
            default=['经济学', '文学', '工学(不含工学照顾专业)', '农学', '管理学']
        )

        if selected_disciplines:
            df_filtered = df_score[df_score['学科门类'].isin(selected_disciplines)]
            fig = px.line(
                df_filtered, x='年份', y='A类总分', color='学科门类',
                markers=True,
                color_discrete_sequence=px.colors.qualitative.Plotly,
                title='各学科国家线(A类)趋势对比'
            )
            fig.update_traces(marker=dict(size=10), line=dict(width=2.5))
            fig.update_layout(
                xaxis=dict(tickvals=[2022, 2023, 2024, 2025]),
                yaxis=dict(range=[230, 380]),
                height=500, hovermode='x unified'
            )
            st.plotly_chart(fig, width='stretch')

        # 变化幅度表
        st.markdown("#### 2022→2025 各学科总分变化")
        df_2022 = df_score[df_score['年份'] == 2022].set_index('学科门类')['A类总分']
        df_2025 = df_score[df_score['年份'] == 2025].set_index('学科门类')['A类总分']
        change_df = pd.DataFrame({
            '2022年': df_2022,
            '2025年': df_2025,
            '变化': (df_2025 - df_2022).astype(int)
        }).sort_values('变化')
        change_df['趋势'] = change_df['变化'].apply(lambda x: '📉 下降' if x < 0 else ('📈 上升' if x > 0 else '➡️ 持平'))
        st.dataframe(change_df, width='stretch', height=600)


# ============================================================
# 省份与高校页
# ============================================================
elif page == "🗺️ 省份与高校":
    st.title("🗺️ 省份报名与985高校招生分析")

    tab1, tab2, tab3 = st.tabs(["省份分布", "高校排名", "推免结构"])

    with tab1:
        st.markdown(f"#### 各省考研报名人数分布 (地图: {2025}年)")

        df_prov = data['province'].copy()
        df_prov['lat'] = df_prov['省份'].map(lambda x: PROVINCE_COORDS.get(x, (None, None))[0])
        df_prov['lon'] = df_prov['省份'].map(lambda x: PROVINCE_COORDS.get(x, (None, None))[1])
        df_map = df_prov.dropna(subset=['lat', 'lon'])
        df_year = df_map[df_map['年份'] == 2025].copy()

        fig = go.Figure(data=go.Scattergeo(
            lon=df_year['lon'], lat=df_year['lat'],
            mode='markers+text',
            text=df_year['省份'],
            textposition='top center',
            textfont=dict(size=10, color='#333', family='Microsoft YaHei'),
            marker=dict(
                size=df_year['报名人数_万'] * 1.2 + 8,
                color=df_year['报名人数_万'],
                colorscale=[
                    [0, '#E3F2FD'], [0.3, '#90CAF9'], [0.6, '#42A5F5'],
                    [0.8, '#1E88E5'], [1, '#0D47A1']
                ],
                cmin=0, cmax=45,
                showscale=True,
                colorbar=dict(title='报名人数(万)', tickfont=dict(size=11)),
                line=dict(color='white', width=1)
            ),
            hovertemplate='<b>%{text}</b><br>报名人数: %{marker.color:.1f}万<extra></extra>'
        ))
        fig.update_layout(
            geo=dict(
                scope='asia', showframe=False, showcoastlines=True,
                coastlinecolor='#ccc', projection_type='mercator',
                lonaxis=dict(range=[75, 140]), lataxis=dict(range=[17, 55]),
                showcountries=True, countrycolor='#ddd',
                bgcolor='rgba(255,255,255,0.95)', showland=True, landcolor='#fafafa'
            ),
            height=550
        )
        st.plotly_chart(fig, width='stretch')

        # Top10 省份 全部年份对比 (分组柱状图)
        st.markdown("#### 2022-2025年报名人数Top10省份 (全年份对比)")
        # 按2025年数据找出Top10省份
        top10_2025 = df_map[df_map['年份'] == 2025].nlargest(10, '报名人数_万')['省份'].tolist()
        df_top10_all = df_map[df_map['省份'].isin(top10_2025)].copy()
        df_top10_all['年份'] = df_top10_all['年份'].astype(str)

        fig_bar = px.bar(
            df_top10_all, x='省份', y='报名人数_万', color='年份',
            barmode='group',
            title='Top10考研大省 2022-2025年报名人数对比',
            color_discrete_sequence=px.colors.qualitative.Plotly,
            text='报名人数_万'
        )
        fig_bar.update_traces(texttemplate='%{text:.1f}', textposition='outside', textfont=dict(size=9))
        fig_bar.update_layout(
            xaxis_title='省份', yaxis_title='报名人数(万)',
            height=500, legend=dict(x=0.02, y=0.98)
        )
        st.plotly_chart(fig_bar, width='stretch')

    with tab2:
        st.markdown(f"#### {2025}年985高校硕士招生规模排行榜 (横向棒棒糖图)")

        df_rank = data['univ_rank']
        df_rank_year = df_rank[df_rank['年份'] == 2025].sort_values('总招生人数', ascending=True)

        fig = go.Figure()
        for _, row in df_rank_year.iterrows():
            fig.add_trace(go.Scatter(
                x=[0, row['总招生人数']],
                y=[row['高校'], row['高校']],
                mode='lines', line=dict(color='#B0BEC5', width=1.5),
                showlegend=False, hoverinfo='skip'
            ))
        fig.add_trace(go.Scatter(
            x=df_rank_year['总招生人数'].values,
            y=df_rank_year['高校'].values,
            mode='markers+text',
            marker=dict(
                size=df_rank_year['总招生人数'].values / 80 + 6,
                color=COLOR_BLUE, line=dict(color='white', width=1.5)
            ),
            text=[f'{v}人' for v in df_rank_year['总招生人数'].values],
            textposition='middle right', textfont=dict(size=10),
            hovertemplate='<b>%{y}</b><br>招生: %{x}人<extra></extra>',
            showlegend=False
        ))
        fig.update_layout(
            xaxis_title='招生总人数(人)', xaxis=dict(gridcolor='#f0f0f0'),
            height=800, margin=dict(l=140, r=60, t=10, b=10)
        )
        st.plotly_chart(fig, width='stretch')

        # Top5高校多年趋势
        st.markdown("#### Top5招生大户 2022-2025年招生趋势")
        top5_2025 = df_rank[df_rank['年份'] == 2025].nlargest(5, '总招生人数')['高校'].tolist()
        df_top5_all = df_rank[df_rank['高校'].isin(top5_2025)].copy()
        df_top5_all['年份_str'] = df_top5_all['年份'].astype(str)

        fig_line = px.line(
            df_top5_all, x='年份_str', y='总招生人数', color='高校',
            markers=True, title='招生规模Top5高校 历年招生人数变化',
            color_discrete_sequence=px.colors.qualitative.Plotly
        )
        fig_line.update_traces(marker=dict(size=10), line=dict(width=2.5))
        fig_line.update_layout(
            xaxis_title='年份', yaxis_title='招生总人数(人)',
            height=450, hovermode='x unified', legend=dict(x=0.02, y=0.98)
        )
        st.plotly_chart(fig_line, width='stretch')

    with tab3:
        st.markdown("#### 985高校推免与统考名额结构变化")

        df_struct = data['univ_struct']
        yearly = df_struct.groupby('年份').agg({
            '总招生人数': 'sum', '推免占比_pct': 'mean'
        }).reset_index()
        yearly['推免人数'] = yearly['总招生人数'] * yearly['推免占比_pct'] / 100
        yearly['统考人数'] = yearly['总招生人数'] - yearly['推免人数']

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(
            name='统考名额', x=yearly['年份'].astype(str),
            y=yearly['统考人数'], marker_color=COLOR_GREEN,
            text=[f'{v:.0f}' for v in yearly['统考人数']],
            textposition='inside', textfont=dict(color='white', size=11)
        ), secondary_y=False)
        fig.add_trace(go.Bar(
            name='推免名额', x=yearly['年份'].astype(str),
            y=yearly['推免人数'], marker_color=COLOR_ORANGE,
            text=[f'{v:.0f}' for v in yearly['推免人数']],
            textposition='inside', textfont=dict(color='white', size=11)
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            name='推免占比(%)', x=yearly['年份'].astype(str),
            y=yearly['推免占比_pct'],
            mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_RED, symbol='diamond'),
            line=dict(width=3, color=COLOR_RED, dash='dash'),
            text=[f'{v:.1f}%' for v in yearly['推免占比_pct']],
            textposition='top center', textfont=dict(size=14, color=COLOR_RED)
        ), secondary_y=True)
        fig.update_layout(
            barmode='stack',
            xaxis_title='年份',
            yaxis=dict(title='招生人数', range=[0, yearly['总招生人数'].max() * 1.2]),
            yaxis2=dict(title='推免占比(%)', range=[20, 60]),
            legend=dict(x=0.02, y=0.98), hovermode='x unified',
            height=500
        )
        st.plotly_chart(fig, width='stretch')

        st.warning("""
        **⚠️ 关键发现**: 985高校推免比例持续上升(平均达到40-50%),
        清华、北大等顶尖高校推免占比超过55%, 统考生进入名校的通道正在收窄。
        但专硕扩招为统考生提供了更多机会。
        """)


# ============================================================
# 趋势预测页
# ============================================================
elif page == "🔮 趋势预测":
    st.title("🔮 考研报名人数趋势预测")
    st.markdown("基于线性回归模型的2026-2027年考研报名人数预估")

    df_reg = data['registration']
    X = df_reg[['年份']].values.astype(float)
    y = df_reg['报名人数_万'].values

    model = LinearRegression()
    model.fit(X, y)

    future_years = np.array([[2026], [2027]])
    predictions = model.predict(future_years)
    y_pred_hist = model.predict(X)
    residual_std = np.std(y - y_pred_hist, ddof=1)

    # 模型公式
    st.markdown("### 📐 模型参数")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("斜率 (年变化量)", f"{model.coef_[0]:.1f}万/年")
    with col_b:
        st.metric("截距", f"{model.intercept_:.0f}")
    with col_c:
        st.metric("残差标准差", f"±{residual_std:.1f}万")

    st.latex(f"y = {model.intercept_:.0f} {model.coef_[0]:.1f} \\times \\text{{年份}}")

    # 预测图表
    st.markdown("### 📈 预测可视化")

    fig = go.Figure()

    # 历史数据
    fig.add_trace(go.Scatter(
        x=df_reg['年份'].tolist(), y=df_reg['报名人数_万'].tolist(),
        mode='lines+markers', name='历史数据',
        marker=dict(size=14, color=COLOR_BLUE),
        line=dict(width=3.5, color=COLOR_BLUE),
        hovertemplate='<b>%{x}年</b><br>实际: %{y}万<extra></extra>'
    ))

    # 拟合线
    all_years_fit = np.linspace(2022, 2027, 100).reshape(-1, 1)
    fit_values = model.predict(all_years_fit)
    fig.add_trace(go.Scatter(
        x=all_years_fit.flatten().tolist(), y=fit_values.tolist(),
        mode='lines', name='线性拟合',
        line=dict(width=2, color=COLOR_GOLD, dash='dash'),
        hovertemplate='拟合: %{y:.1f}万<extra></extra>'
    ))

    # 预测点
    fig.add_trace(go.Scatter(
        x=[2026, 2027], y=predictions.tolist(),
        mode='markers+text', name='预测值',
        marker=dict(size=18, color=COLOR_RED, symbol='star',
                     line=dict(color='white', width=2)),
        text=[f'{p:.0f}万' for p in predictions],
        textposition='top center', textfont=dict(size=16, color=COLOR_RED)
    ))

    # 置信区间
    fig.add_trace(go.Scatter(
        x=[2026, 2027, 2027, 2026, 2026],
        y=[
            float(predictions[0] - 1.96 * residual_std),
            float(predictions[1] - 1.96 * residual_std),
            float(predictions[1] + 1.96 * residual_std),
            float(predictions[0] + 1.96 * residual_std),
            float(predictions[0] - 1.96 * residual_std),
        ],
        mode='lines', fill='toself',
        fillcolor='rgba(196, 78, 82, 0.15)',
        line=dict(color='rgba(196, 78, 82, 0.3)', width=1),
        name='95%置信区间', hoverinfo='skip'
    ))

    fig.add_vline(x=2025.5, line_width=1.5, line_dash='dot', line_color='#999',
                   annotation_text='← 历史 | 预测 →', annotation_position='top')

    fig.update_layout(
        xaxis=dict(tickvals=[2022, 2023, 2024, 2025, 2026, 2027], range=[2021.5, 2027.5]),
        yaxis=dict(range=[300, 520]), height=500,
        legend=dict(x=0.02, y=0.98), hovermode='x'
    )
    st.plotly_chart(fig, width='stretch')

    # 预测结果
    st.markdown("### 🎯 预测结论")
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            "2026年预计报名人数",
            f"{predictions[0]:.0f} 万",
            delta=f"较2025年{predictions[0] - df_reg[df_reg['年份']==2025]['报名人数_万'].values[0]:+.1f}万"
        )
    with col2:
        st.metric(
            "2027年预计报名人数",
            f"{predictions[1]:.0f} 万",
            delta=f"较2026年{predictions[1] - predictions[0]:+.1f}万"
        )

    st.info("""
    **📊 模型解读**: 基于2022-2025年数据, 线性回归显示每年减少约24.3万报名人数。
    在95%置信水平下, 2026年预计在339-418万区间, 2027年在315-393万区间。

    **⚠️ 局限性**: 仅基于4年数据, 且线性模型无法捕捉政策变动(如专硕扩招政策调整)带来的结构性影响。
    实际值可能受经济形势、就业市场变化、政策调整等因素的显著影响。
    """)


# ============================================================
# 底部
# ============================================================
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="font-size:10px; color:#bbb; text-align:center;">
    Built with Streamlit + Plotly<br>
    © 2026 王传康 · 数据可视化课程作业
</div>
""", unsafe_allow_html=True)
