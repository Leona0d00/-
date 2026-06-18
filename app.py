#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Streamlit 交互式 Web 应用: 考研数据可视化分析 (2022-2025)
作者: 王传康 · 学号: 24211870206 · 班级: 24大数据2班
日期: 2026-06-18
功能: 基于Streamlit构建考研数据综合可视化Dashboard
  包含: KPI指标卡片、宏观趋势、国家线分析、省份与高校、趋势预测
风格: 暖色活版印刷 · EB Garamond 字体 · 骨白纸纹质感

运行方式:
  本地 (Windows) : python run_streamlit.py
  云端 (Linux)   : streamlit run app.py
  Streamlit Cloud: 自动检测根目录 app.py
"""

# ==== Windows SSL 证书修复 (仅在 Windows 上激活) ====
import sys, os
if sys.platform == 'win32':
    import ssl
    os.environ['STREAMLIT_GLOBAL_DEVELOPMENT_MODE'] = 'false'
    _original_create_default_context = ssl.create_default_context
    def _patched_create_default_context(*args, **kwargs):
        try:
            return _original_create_default_context(*args, **kwargs)
        except ssl.SSLError:
            return ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ssl.create_default_context = _patched_create_default_context

import io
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
# 暖色活版印刷配色系统
# ============================================================
COLOR_TERRACOTTA = '#C4734F'   # 赤陶 — 主强调色
COLOR_AMBER = '#D4943A'       # 琥珀 — 次要强调
COLOR_RUST = '#A0523C'        # 铁锈红 — 对比/警示
COLOR_SAGE = '#8B9A7B'        # 鼠尾草绿 — 积极/增长
COLOR_INK = '#3B2F2F'         # 深棕墨 — 主文字
COLOR_INK_LIGHT = '#6B5B5B'   # 浅墨 — 辅助文字
COLOR_BONE = '#F5F0E8'        # 骨白 — 页面背景
COLOR_CREAM = '#FBF7F0'       # 奶油色 — 卡片背景
COLOR_PARCHMENT = '#EDE4D3'   # 羊皮纸 — 边框/分隔线

# 旧颜色别名 (保持兼容)
COLOR_BLUE = COLOR_TERRACOTTA
COLOR_GOLD = COLOR_AMBER
COLOR_RED = COLOR_RUST
COLOR_GREEN = COLOR_SAGE
COLOR_ORANGE = COLOR_AMBER

FONT_FAMILY = "'EB Garamond', 'Noto Serif SC', Georgia, serif"
GRID_COLOR = 'rgba(59,47,47,0.06)'

# ============================================================
# 全局 CSS 注入 — 暖色活版印刷风格
# ============================================================
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&display=swap');

  /* 全局背景与纸纹 */
  .stApp {
    background-color: #F5F0E8;
    background-image:
      repeating-linear-gradient(180deg, transparent 0px, transparent 3px, rgba(59,47,47,0.01) 3px, rgba(59,47,47,0.01) 6px);
  }

  /* 主体字体 */
  html, body, .stApp, .stMarkdown, p, div {
    font-family: 'EB Garamond', 'Noto Serif SC', Georgia, serif;
    color: #3B2F2F;
  }

  /* 标题 — small-caps 暖色 */
  h1, h2, h3, h4 {
    font-family: 'EB Garamond', 'Noto Serif SC', Georgia, serif !important;
    font-variant: small-caps;
    color: #3B2F2F !important;
    letter-spacing: 0.03em;
  }
  h1 { font-size: 2.4rem !important; }
  h2 { font-size: 1.8rem !important; }
  h3 { font-size: 1.3rem !important; }

  /* KPI 卡片 — 活版凹陷 */
  [data-testid="stMetric"] {
    background-color: #FBF7F0;
    border: 1px solid #EDE4D3;
    border-radius: 2px;
    padding: 1rem;
    box-shadow:
      inset 0 1px 0 rgba(255,255,255,0.85),
      0 2px 0 rgba(255,255,255,0.6),
      0 -1px 0 rgba(59,47,47,0.04),
      0 3px 8px rgba(59,47,47,0.03);
    transition: all 0.4s ease;
  }
  [data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow:
      inset 0 1px 0 rgba(255,255,255,0.9),
      0 3px 0 rgba(255,255,255,0.7),
      0 8px 20px rgba(59,47,47,0.08);
  }
  [data-testid="stMetric"] label {
    font-family: 'EB Garamond', Georgia, serif !important;
    font-size: 0.85rem !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #C4734F !important;
  }
  [data-testid="stMetric"] [data-testid="stMetricValue"] {
    font-family: 'EB Garamond', Georgia, serif !important;
    font-size: 2.2rem !important;
    font-variant: small-caps;
    color: #3B2F2F !important;
  }

  /* 侧边栏 */
  [data-testid="stSidebar"] {
    background-color: #FBF7F0;
    border-right: 1px solid #EDE4D3;
  }
  [data-testid="stSidebar"] .stMarkdown h2 {
    color: #C4734F !important;
    text-shadow: 0 1px 1px rgba(255,255,255,0.7), 0 -1px 1px rgba(59,47,47,0.08);
  }
  [data-testid="stSidebar"] hr {
    border-color: #EDE4D3;
  }

  /* 标签页 */
  .stTabs [data-baseweb="tab"] {
    font-family: 'EB Garamond', Georgia, serif !important;
    font-size: 1rem;
    color: #6B5B5B;
  }
  .stTabs [data-baseweb="tab"][aria-selected="true"] {
    color: #C4734F;
    border-bottom-color: #C4734F;
  }

  /* Info/Warning 框 */
  .stAlert {
    background-color: #FBF7F0 !important;
    border: 1px solid #EDE4D3 !important;
    border-radius: 2px !important;
    color: #3B2F2F !important;
  }

  /* 按钮 */
  .stButton > button {
    font-family: 'EB Garamond', Georgia, serif !important;
    background-color: #C4734F !important;
    color: #FBF7F0 !important;
    border: none !important;
    border-radius: 2px !important;
    letter-spacing: 0.06em;
  }
  .stButton > button:hover {
    background-color: #A0523C !important;
  }

  /* DataFrame 表格 */
  [data-testid="stDataFrame"] {
    font-family: 'EB Garamond', Georgia, serif !important;
  }

  /* 图表容器 */
  .js-plotly-plot, .plot-container {
    font-family: 'EB Garamond', Georgia, serif !important;
  }
</style>
""", unsafe_allow_html=True)

# ============================================================
# 路径配置 (相对路径, 兼容本地和云端部署)
# ============================================================
BASE_DIR = Path(__file__).parent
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
# 通用图表布局函数
# ============================================================
def apply_warm_layout(fig, title_text, subtitle_text=None, height=500):
    """统一应用暖色活版印刷布局"""
    title_html = f'<b>{title_text}</b>'
    if subtitle_text:
        title_html += f'<br><span style="font-size:13px;color:#6B5B5B;font-weight:400;">{subtitle_text}</span>'

    fig.update_layout(
        title=dict(text=title_html, font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY),
                    x=0, xanchor='left'),
        font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
        plot_bgcolor='rgba(245,240,232,0.5)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=height,
        margin=dict(l=20, r=20, t=60, b=20),
        hovermode='x unified',
        legend=dict(font=dict(size=11, family=FONT_FAMILY),
                    bgcolor='rgba(245,240,232,0.8)', bordercolor=COLOR_PARCHMENT,
                    orientation='h', x=0.02, y=0.98),
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zeroline=False)
    fig.update_yaxes(gridcolor=GRID_COLOR, zeroline=False)
    return fig


# ============================================================
# 侧边栏导航
# ============================================================
st.sidebar.markdown("""
<div style="text-align:center; padding:15px 0;">
    <h2 style="color:#C4734F; margin:0; font-family:'EB Garamond',Georgia,serif; font-variant:small-caps;">
        📊 考研数据可视化
    </h2>
    <p style="color:#6B5B5B; font-size:12px; font-style:italic;">2022-2025 · 交互式分析平台</p>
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
<div style="font-size:11px; color:#6B5B5B; text-align:center; font-style:italic;">
    <b>数据来源</b><br>
    教育部 · 研招网 · 国家统计局<br>
    <b>作者</b>: 王传康<br>
    <b>学号</b>: 24211870206<br>
    <span style="font-size:9px;">暖色活版印刷风格 · EB Garamond</span>
</div>
""", unsafe_allow_html=True)


# ============================================================
# 首页概览
# ============================================================
if page == "🏠 首页概览":
    st.title("🏠 考研数据可视化 — 首页概览")
    st.markdown("### 核心问题: **考研热度是否在降温?**")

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
    score_df = data['score_trend']
    avg_2022 = score_df[score_df['年份'] == 2022]['A类总分'].mean()
    avg_2025 = score_df[score_df['年份'] == 2025]['A类总分'].mean()
    score_change = avg_2025 - avg_2022

    with col1:
        st.metric(label="2025年考研报名人数", value=f"{latest_reg:.0f} 万",
                  delta=f"{reg_change:+.1f}%", delta_color="inverse")
    with col2:
        st.metric(label="2025年录取率", value=f"{latest_rate:.1f}%",
                  delta=f"{latest_rate - rate_2022:+.1f}% vs 2022", delta_color="normal")
    with col3:
        st.metric(label="专硕占比", value=f"{latest_zhuan:.1f}%",
                  delta="持续扩大", delta_color="off")
    with col4:
        st.metric(label="国家线平均变化", value=f"{avg_2025:.0f}分",
                  delta=f"{score_change:+.1f} vs 2022", delta_color="inverse")

    st.markdown("---")
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### 报名人数与录取人数趋势")
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            x=df_reg['年份'].astype(str), y=df_reg['报名人数_万'],
            name='报名人数(万)', marker_color=COLOR_TERRACOTTA,
            text=df_reg['报名人数_万'], textposition='outside',
            textfont=dict(family=FONT_FAMILY, color=COLOR_TERRACOTTA)))
        fig1.add_trace(go.Scatter(
            x=data['admission']['年份'].astype(str), y=data['admission']['硕士录取人数_万'],
            name='硕士录取(万)', mode='lines+markers',
            marker=dict(size=10, color=COLOR_RUST), line=dict(width=3, color=COLOR_RUST), yaxis='y2'))
        fig1 = apply_warm_layout(fig1, '报名人数与录取人数', '2022-2025 · 双轴趋势', height=380)
        fig1.update_layout(
            yaxis=dict(title='报名人数(万)', range=[0, 550], gridcolor=GRID_COLOR,
                       title_font=dict(color=COLOR_TERRACOTTA)),
            yaxis2=dict(title='录取人数(万)', overlaying='y', side='right', range=[100, 135],
                        gridcolor='rgba(59,47,47,0.03)', title_font=dict(color=COLOR_RUST)))
        st.plotly_chart(fig1, width='stretch')

    with col_right:
        st.markdown("#### 报录比与录取率变化")
        fig2 = make_subplots(rows=2, cols=1, shared_xaxes=True,
                             subplot_titles=('<b>报录比</b>', '<b>录取率(%)</b>'), vertical_spacing=0.15)
        fig2.add_trace(go.Scatter(
            x=df_ratio['年份'].astype(str), y=df_ratio['整体报录比'],
            mode='lines+markers', marker=dict(size=10, color=COLOR_TERRACOTTA),
            line=dict(width=2.5, color=COLOR_TERRACOTTA)), row=1, col=1)
        fig2.add_trace(go.Scatter(
            x=df_ratio['年份'].astype(str), y=df_ratio['录取率_pct'],
            mode='lines+markers', marker=dict(size=10, color=COLOR_SAGE),
            line=dict(width=2.5, color=COLOR_SAGE)), row=2, col=1)
        fig2.update_layout(
            title=dict(text='<b>报录比与录取率</b><br>'
                       '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2022-2025</span>',
                       font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'),
            font=dict(family=FONT_FAMILY, size=13, color=COLOR_INK),
            plot_bgcolor='rgba(245,240,232,0.5)', paper_bgcolor='rgba(0,0,0,0)',
            height=380, showlegend=False,
            margin=dict(l=20, r=20, t=60, b=20))
        fig2.update_xaxes(gridcolor=GRID_COLOR)
        fig2.update_yaxes(gridcolor=GRID_COLOR)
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
        df_reg = data['registration']; df_adm = data['admission']
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(
            x=df_reg['年份'].astype(str), y=df_reg['报名人数_万'],
            name='报名人数(万)', marker_color=COLOR_TERRACOTTA,
            text=df_reg['报名人数_万'], textposition='outside',
            textfont=dict(size=14, color=COLOR_TERRACOTTA, family=FONT_FAMILY)
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            x=df_adm['年份'].astype(str), y=df_adm['硕士录取人数_万'],
            name='硕士录取(万)', mode='lines+markers+text',
            marker=dict(size=12, color=COLOR_RUST), line=dict(width=3, color=COLOR_RUST),
            text=df_adm['硕士录取人数_万'], textposition='top center',
            textfont=dict(size=14, color=COLOR_RUST, family=FONT_FAMILY)
        ), secondary_y=True)
        fig = apply_warm_layout(fig, '全国考研报名与录取趋势', '2022-2025 · 双轴对比')
        fig.update_layout(
            yaxis=dict(title='报名人数(万)', range=[0, 550], gridcolor=GRID_COLOR,
                       title_font=dict(color=COLOR_TERRACOTTA)),
            yaxis2=dict(title='录取人数(万)', range=[100, 135], gridcolor='rgba(59,47,47,0.03)',
                        title_font=dict(color=COLOR_RUST)))
        st.plotly_chart(fig, width='stretch')

        col_a, col_b = st.columns(2)
        with col_a: st.metric("2023年报名峰值", "474万", "较2022年+3.7%")
        with col_b: st.metric("2025年报名谷值", "388万", "较2023年-18.1%")

    with tab2:
        st.markdown("#### 报录比与录取率变化")
        df_ratio = data['ratio']
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                             subplot_titles=('<b>整体报录比(竞争激烈度)</b>', '<b>录取率(%)</b>'), vertical_spacing=0.12)
        fig.add_trace(go.Scatter(
            x=df_ratio['年份'].astype(str), y=df_ratio['整体报录比'],
            mode='lines+markers+text', name='报录比', marker=dict(size=14, color=COLOR_TERRACOTTA),
            line=dict(width=3, color=COLOR_TERRACOTTA),
            text=[f'{v:.2f}:1' for v in df_ratio['整体报录比']], textposition='top center',
            textfont=dict(family=FONT_FAMILY, color=COLOR_TERRACOTTA)
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df_ratio['年份'].astype(str), y=df_ratio['录取率_pct'],
            mode='lines+markers+text', name='录取率', marker=dict(size=14, color=COLOR_SAGE),
            line=dict(width=3, color=COLOR_SAGE),
            text=[f'{v:.1f}%' for v in df_ratio['录取率_pct']], textposition='top center',
            textfont=dict(family=FONT_FAMILY, color=COLOR_SAGE)
        ), row=2, col=1)
        fig.update_layout(
            title=dict(text='<b>报录比与录取率趋势</b>',
                       font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'),
            font=dict(family=FONT_FAMILY), plot_bgcolor='rgba(245,240,232,0.5)',
            paper_bgcolor='rgba(0,0,0,0)', height=500, showlegend=False)
        fig.update_xaxes(gridcolor=GRID_COLOR)
        fig.update_yaxes(gridcolor=GRID_COLOR)
        st.plotly_chart(fig, width='stretch')

    with tab3:
        st.markdown("#### 学术学位与专业学位硕士招生趋势")
        df_deg = data['degree']
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Scatter(
            name='学术学位硕士', x=df_deg['年份'].astype(str), y=df_deg['学术学位硕士_万'],
            mode='lines+markers+text', marker=dict(size=12, color=COLOR_TERRACOTTA),
            line=dict(width=3, color=COLOR_TERRACOTTA),
            text=[f'{v}万' for v in df_deg['学术学位硕士_万']],
            textposition='bottom center', textfont=dict(size=11, color=COLOR_TERRACOTTA, family=FONT_FAMILY),
            fill='tozeroy', fillcolor='rgba(196,115,79,0.08)'
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            name='专业学位硕士', x=df_deg['年份'].astype(str), y=df_deg['专业学位硕士_万'],
            mode='lines+markers+text', marker=dict(size=12, color=COLOR_AMBER),
            line=dict(width=3, color=COLOR_AMBER),
            text=[f'{v}万' for v in df_deg['专业学位硕士_万']],
            textposition='top center', textfont=dict(size=11, color=COLOR_AMBER, family=FONT_FAMILY),
            fill='tozeroy', fillcolor='rgba(212,148,58,0.08)'
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            name='专硕占比(%)', x=df_deg['年份'].astype(str), y=df_deg['专硕占比_pct'],
            mode='lines+markers+text', marker=dict(size=14, color=COLOR_RUST, symbol='diamond'),
            line=dict(width=2.5, color=COLOR_RUST, dash='dot'),
            text=[f'{v:.1f}%' for v in df_deg['专硕占比_pct']],
            textposition='top center', textfont=dict(size=13, color=COLOR_RUST, family=FONT_FAMILY)
        ), secondary_y=True)
        fig = apply_warm_layout(fig, '学硕与专硕招生趋势及专硕占比变化', '2022-2025 · 专硕占比持续攀升至67.9%')
        fig.update_layout(
            yaxis=dict(title='招生人数(万)', range=[0, 130], gridcolor=GRID_COLOR),
            yaxis2=dict(title='专硕占比(%)', range=[50, 80], gridcolor='rgba(59,47,47,0.03)',
                        title_font=dict(color=COLOR_RUST)))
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
            z=pivot.values, x=[str(y) for y in pivot.columns], y=pivot.index.tolist(),
            colorscale=[[0, COLOR_CREAM], [0.4, COLOR_AMBER], [1, COLOR_RUST]],
            zmin=240, zmax=370, text=[[f'{v}' for v in row] for row in pivot.values],
            texttemplate='%{text}', textfont=dict(size=13, color=COLOR_INK, family=FONT_FAMILY),
            colorbar=dict(title='A类总分', tickfont=dict(size=11, family=FONT_FAMILY))))
        fig = apply_warm_layout(fig, '各学科门类国家线(A类)热力图', '2022-2025 · 暖色梯度表示分数线高低')
        fig.update_layout(xaxis=dict(title='年份', side='top'))
        st.plotly_chart(fig, width='stretch')

    with tab2:
        st.markdown("#### 学科选择对比")
        available_disciplines = sorted(df_score['学科门类'].unique())
        selected_disciplines = st.multiselect(
            "选择要对比的学科 (建议3-5个)", available_disciplines,
            default=['经济学', '文学', '工学(不含工学照顾专业)', '农学', '管理学'])
        if selected_disciplines:
            df_filtered = df_score[df_score['学科门类'].isin(selected_disciplines)]
            warm_disc_colors = [COLOR_TERRACOTTA, COLOR_RUST, COLOR_AMBER, COLOR_SAGE, '#7B8FA1', COLOR_INK_LIGHT]
            fig = px.line(df_filtered, x='年份', y='A类总分', color='学科门类', markers=True,
                          color_discrete_sequence=warm_disc_colors,
                          title='各学科国家线(A类)趋势对比')
            fig.update_traces(marker=dict(size=10), line=dict(width=2.5))
            fig = apply_warm_layout(fig, '各学科国家线(A类)趋势对比', '2022-2025 · 点击图例筛选学科')
            fig.update_layout(xaxis=dict(tickvals=[2022, 2023, 2024, 2025]),
                            yaxis=dict(range=[230, 380]))
            st.plotly_chart(fig, width='stretch')

        st.markdown("#### 2022→2025 各学科总分变化")
        df_2022 = df_score[df_score['年份'] == 2022].set_index('学科门类')['A类总分']
        df_2025 = df_score[df_score['年份'] == 2025].set_index('学科门类')['A类总分']
        change_df = pd.DataFrame({'2022年': df_2022, '2025年': df_2025,
            '变化': (df_2025 - df_2022).astype(int)}).sort_values('变化')
        change_df['趋势'] = change_df['变化'].apply(
            lambda x: '📉 下降' if x < 0 else ('📈 上升' if x > 0 else '➡️ 持平'))
        st.dataframe(change_df, width='stretch', height=600)


# ============================================================
# 省份与高校页
# ============================================================
elif page == "🗺️ 省份与高校":
    st.title("🗺️ 省份报名与985高校招生分析")

    tab1, tab2, tab3 = st.tabs(["省份分布", "高校排名", "推免结构"])

    with tab1:
        st.markdown("#### 各省考研报名人数分布 (地图: 2025年)")
        df_prov = data['province'].copy()
        df_prov['lat'] = df_prov['省份'].map(lambda x: PROVINCE_COORDS.get(x, (None, None))[0])
        df_prov['lon'] = df_prov['省份'].map(lambda x: PROVINCE_COORDS.get(x, (None, None))[1])
        df_map = df_prov.dropna(subset=['lat', 'lon'])
        df_year = df_map[df_map['年份'] == 2025].copy()

        fig = go.Figure(data=go.Scattergeo(
            lon=df_year['lon'], lat=df_year['lat'], mode='markers+text',
            text=df_year['省份'], textposition='top center',
            textfont=dict(size=10, color=COLOR_INK, family=FONT_FAMILY),
            marker=dict(size=df_year['报名人数_万'] * 1.2 + 8, color=df_year['报名人数_万'],
                colorscale=[[0, COLOR_CREAM], [0.3, COLOR_AMBER], [0.6, COLOR_TERRACOTTA], [1, COLOR_RUST]],
                cmin=0, cmax=45, showscale=True,
                colorbar=dict(title='报名人数(万)', tickfont=dict(size=11, family=FONT_FAMILY)),
                line=dict(color='white', width=1)),
            hovertemplate='<b>%{text}</b><br>报名人数: %{marker.color:.1f}万<extra></extra>'))
        fig.update_layout(
            title=dict(text='<b>各省考研报名人数分布图</b><br>'
                       '<span style="font-size:13px;color:#6B5B5B;font-weight:400;">2025年 · Scattergeo 气泡地图</span>',
                       font=dict(size=20, color=COLOR_INK, family=FONT_FAMILY), x=0, xanchor='left'),
            font=dict(family=FONT_FAMILY), paper_bgcolor='rgba(0,0,0,0)',
            geo=dict(scope='asia', showframe=True, showcoastlines=True,
                coastlinecolor='rgba(59,47,47,0.35)',
                projection_type='mercator', lonaxis=dict(range=[75, 140]), lataxis=dict(range=[17, 55]),
                showcountries=True, countrycolor='rgba(59,47,47,0.18)',
                showocean=True, oceancolor='rgba(245,240,232,0.35)',
                bgcolor='rgba(245,240,232,0.6)', showland=True, landcolor='rgba(245,240,232,0.75)'),
            height=550)
        st.plotly_chart(fig, width='stretch')

        st.markdown("#### 2022-2025年报名人数Top10省份 (全年份对比)")
        top10_2025 = df_map[df_map['年份'] == 2025].nlargest(10, '报名人数_万')['省份'].tolist()
        df_top10_all = df_map[df_map['省份'].isin(top10_2025)].copy()
        df_top10_all['年份'] = df_top10_all['年份'].astype(str)
        warm_bar_colors = [COLOR_TERRACOTTA, COLOR_RUST, COLOR_AMBER, COLOR_SAGE]
        fig_bar = px.bar(df_top10_all, x='省份', y='报名人数_万', color='年份', barmode='group',
                         title='Top10考研大省 2022-2025年报名人数对比',
                         color_discrete_sequence=warm_bar_colors, text='报名人数_万')
        fig_bar.update_traces(texttemplate='%{text:.1f}', textposition='outside', textfont=dict(size=9))
        fig_bar = apply_warm_layout(fig_bar, 'Top10考研大省报名人数对比', '2022-2025 · 分组柱状图')
        fig_bar.update_layout(xaxis_title='省份', yaxis_title='报名人数(万)')
        st.plotly_chart(fig_bar, width='stretch')

    with tab2:
        st.markdown("#### 2025年985高校硕士招生规模排行榜 (横向棒棒糖图)")
        df_rank = data['univ_rank']
        df_rank_year = df_rank[df_rank['年份'] == 2025].sort_values('总招生人数', ascending=True)
        fig = go.Figure()
        for _, row in df_rank_year.iterrows():
            fig.add_trace(go.Scatter(
                x=[0, row['总招生人数']], y=[row['高校'], row['高校']],
                mode='lines', line=dict(color='rgba(59,47,47,0.15)', width=1.5),
                showlegend=False, hoverinfo='skip'))
        fig.add_trace(go.Scatter(
            x=df_rank_year['总招生人数'].values, y=df_rank_year['高校'].values,
            mode='markers+text',
            marker=dict(size=df_rank_year['总招生人数'].values / 80 + 6, color=COLOR_TERRACOTTA,
                        line=dict(color='white', width=1.5)),
            text=[f'{v}人' for v in df_rank_year['总招生人数'].values],
            textposition='middle right', textfont=dict(size=10, family=FONT_FAMILY),
            hovertemplate='<b>%{y}</b><br>招生: %{x}人<extra></extra>', showlegend=False))
        fig = apply_warm_layout(fig, '985高校硕士招生规模排行榜', '2025年 · Top30高校')
        fig.update_layout(xaxis_title='招生总人数(人)', xaxis=dict(gridcolor=GRID_COLOR),
                          height=800, margin=dict(l=140, r=60, t=70, b=20))
        st.plotly_chart(fig, width='stretch')

        st.markdown("#### Top5招生大户 2022-2025年招生趋势")
        top5_2025 = df_rank[df_rank['年份'] == 2025].nlargest(5, '总招生人数')['高校'].tolist()
        df_top5_all = df_rank[df_rank['高校'].isin(top5_2025)].copy()
        df_top5_all['年份_str'] = df_top5_all['年份'].astype(str)
        fig_line = px.line(df_top5_all, x='年份_str', y='总招生人数', color='高校', markers=True,
                           title='招生规模Top5高校 历年招生人数变化',
                           color_discrete_sequence=[COLOR_TERRACOTTA, COLOR_RUST, COLOR_AMBER, COLOR_SAGE, '#7B8FA1'])
        fig_line.update_traces(marker=dict(size=10), line=dict(width=2.5))
        fig_line = apply_warm_layout(fig_line, 'Top5招生大户历年变化', '2022-2025')
        fig_line.update_layout(xaxis_title='年份', yaxis_title='招生总人数(人)')
        st.plotly_chart(fig_line, width='stretch')

    with tab3:
        st.markdown("#### 985高校推免与统考名额结构变化")
        df_struct = data['univ_struct']
        yearly = df_struct.groupby('年份').agg({'总招生人数': 'sum', '推免占比_pct': 'mean'}).reset_index()
        yearly['推免人数'] = yearly['总招生人数'] * yearly['推免占比_pct'] / 100
        yearly['统考人数'] = yearly['总招生人数'] - yearly['推免人数']

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(name='统考名额', x=yearly['年份'].astype(str), y=yearly['统考人数'],
            marker_color=COLOR_SAGE, text=[f'{v:.0f}' for v in yearly['统考人数']],
            textposition='inside', textfont=dict(color='white', size=11, family=FONT_FAMILY)), secondary_y=False)
        fig.add_trace(go.Bar(name='推免名额', x=yearly['年份'].astype(str), y=yearly['推免人数'],
            marker_color=COLOR_AMBER, text=[f'{v:.0f}' for v in yearly['推免人数']],
            textposition='inside', textfont=dict(color='white', size=11, family=FONT_FAMILY)), secondary_y=False)
        fig.add_trace(go.Scatter(name='推免占比(%)', x=yearly['年份'].astype(str), y=yearly['推免占比_pct'],
            mode='lines+markers+text', marker=dict(size=12, color=COLOR_RUST, symbol='diamond'),
            line=dict(width=3, color=COLOR_RUST, dash='dash'),
            text=[f'{v:.1f}%' for v in yearly['推免占比_pct']],
            textposition='top center', textfont=dict(size=14, color=COLOR_RUST, family=FONT_FAMILY)), secondary_y=True)
        fig = apply_warm_layout(fig, '985高校推免与统考名额结构变化', '2022-2025 · 推免占比持续攀升压缩统考空间')
        fig.update_layout(barmode='stack',
            yaxis=dict(title='招生人数', range=[0, yearly['总招生人数'].max() * 1.2], gridcolor=GRID_COLOR),
            yaxis2=dict(title='推免占比(%)', range=[20, 60], gridcolor='rgba(59,47,47,0.03)',
                        title_font=dict(color=COLOR_RUST)))
        st.plotly_chart(fig, width='stretch')

        st.warning("""
        **⚠️ 关键发现**: 985高校推免比例持续上升(平均达到40-50%),
        清华、北大等顶尖高校推免占比超过55%, 统考生进入名校的通道正在收窄。
        但专硕扩招为统考生提供了更多机会。""")


# ============================================================
# 趋势预测页
# ============================================================
elif page == "🔮 趋势预测":
    st.title("🔮 考研报名人数趋势预测")
    st.markdown("基于线性回归模型的2026-2027年考研报名人数预估")

    df_reg = data['registration']
    X = df_reg[['年份']].values.astype(float)
    y = df_reg['报名人数_万'].values
    model = LinearRegression(); model.fit(X, y)
    future_years = np.array([[2026], [2027]])
    predictions = model.predict(future_years)
    y_pred_hist = model.predict(X)
    residual_std = np.std(y - y_pred_hist, ddof=1)

    st.markdown("### 📐 模型参数")
    col_a, col_b, col_c = st.columns(3)
    with col_a: st.metric("斜率 (年变化量)", f"{model.coef_[0]:.1f}万/年")
    with col_b: st.metric("截距", f"{model.intercept_:.0f}")
    with col_c: st.metric("残差标准差", f"±{residual_std:.1f}万")
    st.latex(f"y = {model.intercept_:.0f} {model.coef_[0]:.1f} \\times \\text{{年份}}")

    st.markdown("### 📈 预测可视化")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_reg['年份'].tolist(), y=df_reg['报名人数_万'].tolist(),
        mode='lines+markers', name='历史数据', marker=dict(size=14, color=COLOR_TERRACOTTA),
        line=dict(width=3.5, color=COLOR_TERRACOTTA)))
    all_years_fit = np.linspace(2022, 2027, 100).reshape(-1, 1)
    fit_values = model.predict(all_years_fit)
    fig.add_trace(go.Scatter(x=all_years_fit.flatten().tolist(), y=fit_values.tolist(),
        mode='lines', name='线性拟合', line=dict(width=2, color=COLOR_AMBER, dash='dash')))
    fig.add_trace(go.Scatter(x=[2026, 2027], y=predictions.tolist(),
        mode='markers+text', name='预测值',
        marker=dict(size=18, color=COLOR_RUST, symbol='star', line=dict(color='white', width=2)),
        text=[f'{p:.0f}万' for p in predictions], textposition='top center',
        textfont=dict(size=16, color=COLOR_RUST, family=FONT_FAMILY)))
    fig.add_trace(go.Scatter(
        x=[2026, 2027, 2027, 2026, 2026],
        y=[float(predictions[0]-1.96*residual_std), float(predictions[1]-1.96*residual_std),
           float(predictions[1]+1.96*residual_std), float(predictions[0]+1.96*residual_std),
           float(predictions[0]-1.96*residual_std)],
        mode='lines', fill='toself', fillcolor='rgba(196,115,79,0.12)',
        line=dict(color='rgba(196,115,79,0.3)', width=1), name='95%置信区间', hoverinfo='skip'))
    fig.add_vline(x=2025.5, line_width=1.5, line_dash='dot', line_color=COLOR_INK_LIGHT,
                   annotation_text='← 历史 | 预测 →', annotation_position='top',
                   annotation_font=dict(color=COLOR_INK_LIGHT, family=FONT_FAMILY))
    fig = apply_warm_layout(fig, '考研报名人数趋势预测 (线性回归 · 2026-2027)', '历史拟合 + 95%置信区间')
    fig.update_layout(xaxis=dict(tickvals=[2022, 2023, 2024, 2025, 2026, 2027], range=[2021.5, 2027.5]),
                      yaxis=dict(range=[300, 520]))
    st.plotly_chart(fig, width='stretch')

    st.markdown("### 🎯 预测结论")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("2026年预计报名人数", f"{predictions[0]:.0f} 万",
                  delta=f"较2025年{predictions[0] - df_reg[df_reg['年份']==2025]['报名人数_万'].values[0]:+.1f}万")
    with col2:
        st.metric("2027年预计报名人数", f"{predictions[1]:.0f} 万",
                  delta=f"较2026年{predictions[1] - predictions[0]:+.1f}万")
    st.info("""
    **📊 模型解读**: 基于2022-2025年数据, 线性回归显示每年减少约24.3万报名人数。
    在95%置信水平下, 2026年预计在339-418万区间, 2027年在315-393万区间。
    **⚠️ 局限性**: 仅基于4年数据, 且线性模型无法捕捉政策变动带来的结构性影响。
    """)


# ============================================================
# 底部
# ============================================================
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="font-size:10px; color:#6B5B5B; text-align:center; font-style:italic;">
    Built with Streamlit + Plotly<br>
    © 2026 王传康 · 数据可视化课程作业<br>
    <span style="font-size:8px;">暖色活版印刷风格 · EB Garamond</span>
</div>
""", unsafe_allow_html=True)
