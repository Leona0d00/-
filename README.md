# 📊 考研数据可视化分析平台 (2022-2025)

**课程**: 数据可视化课程论文  
**作者**: 王传康 | **学号**: 24211870206 | **班级**: 24大数据2班  

---

## 🎨 设计系统

本项目采用 **暖色活版印刷风格 (Warm Letterpress)** 作为统一视觉语言：

| 维度 | 规范 |
|------|------|
| **字体** | [EB Garamond](https://fonts.google.com/specimen/EB+Garamond) (Google Fonts) + Noto Serif SC 中文回退 |
| **主色调** | 赤陶 `#C4734F` · 琥珀 `#D4943A` · 铁锈红 `#A0523C` · 鼠尾草绿 `#8B9A7B` |
| **背景** | 骨白 `#F5F0E8` + 纸纹纹理 |
| **卡片** | 奶油色 `#FBF7F0` + 羊皮纸边框 `#EDE4D3` + 活版凹凸阴影 |
| **排版** | 非对称边距、左对齐标题、上轻下重、small-caps 标题 |
| **质感** | CSS text-shadow 凹凸效果 + box-shadow 压痕模拟活版印刷 |

---

## 🎯 核心问题

**考研热度是否在降温？** —— 基于2022-2025年全国考研数据的多维度交互式可视化分析。

---

## 📁 项目结构

```
数据可视化期末作业/
├── run_streamlit.py              # ⚠️ Streamlit 安全启动器 (必须使用!)
├── app.py                        # Streamlit 交互式 Web 应用
├── README.md                     # 本文件
│
├── data/                         # 数据集 (24个文件)
│   ├── 全国考研报名人数.csv
│   ├── 全国研究生录取人数.csv
│   ├── 考研报录比.csv
│   ├── 学术学位与专业学位招生比例.csv
│   ├── 国家线_各学科逐年趋势.csv
│   ├── 各省考研报名人数_长格式.csv
│   ├── 985高校招生结构分析.csv
│   ├── 985高校招生规模排名.csv
│   └── ... (共19个CSV + 5个JSON文件)
│
├── scripts/                      # Python 脚本
│   ├── 01~05_*.py                # 数据采集 (5个)
│   ├── macro_trends.py           # 可视化: 宏观趋势 (3张图表)
│   ├── score_lines.py            # 可视化: 国家线分析 (2张图表)
│   ├── province_university.py    # 可视化: 省份+高校 (3张图表)
│   ├── trend_prediction.py       # 可视化: 趋势预测模型
│   ├── app.py                    # Web应用副本
│   ├── generate_paper.py         # 文档生成: Word论文
│   └── generate_png.py           # 辅助工具: PNG批量导出
│
├── 模版/                         # 🆕 网页排版设计模版
│   ├── scripts/                  # 5个模版生成脚本
│   │   ├── template_w01_editorial.py          # 编辑特辑布局
│   │   ├── template_w02_asymmetric_cards.py   # 非对称卡片布局
│   │   ├── template_w03_narrative_scroll.py   # 叙事滚动布局
│   │   ├── template_w04_typographic_dashboard.py  # 字体排印仪表板
│   │   └── template_w05_gallery_masonry.py    # 画廊瀑布布局
│   └── picture/                  # 5个独立HTML网页模版
│       ├── template_w01_编辑特辑.html
│       ├── template_w02_非对称卡片.html
│       ├── template_w03_叙事滚动.html
│       ├── template_w04_字体排印仪表板.html
│       └── template_w05_画廊瀑布.html
│
└── 结果文档/                     # 输出成果
    ├── 数据可视化课程论文_王传康.docx    # 论文 (~11,600字)
    ├── *.html                      # 9张交互式图表
    └── *.png                       # 9张静态截图
```

---

## 🚀 快速启动

### 环境要求

```bash
conda activate class-test
```

确保已安装依赖: `streamlit`, `plotly`, `pandas`, `numpy`, `scikit-learn`, `python-docx`, `kaleido`

---

### ⚠️ 重要：必须使用安全启动器!

```bash
# ❌ 错误方式 — 会因 SSL 证书错误而崩溃
streamlit run app.py

# ✅ 正确方式 — 使用项目根目录下的安全启动器
python run_streamlit.py
```

启动后浏览器访问: **http://localhost:8501**

---

### 生成可视化图表

```bash
# 独立运行各可视化脚本 (生成 HTML + PNG)
python scripts/macro_trends.py
python scripts/score_lines.py
python scripts/province_university.py
python scripts/trend_prediction.py
```

---

## 📊 可视化图表清单

| # | 图表 | 文件 | 类型 |
|---|------|------|------|
| 1 | 报名人数与录取人数双轴图 | `宏观趋势_报名与录取双轴图.html` | 双Y轴柱状+折线 |
| 2 | 报录比与录取率趋势 | `宏观趋势_报录比与录取率.html` | 双面板子图 |
| 3 | 学硕与专硕招生趋势 | `宏观趋势_学硕专硕结构.html` | 双轴折线面积图 |
| 4 | 各学科国家线热力图 | `国家线_学科热力图.html` | 热力图 |
| 5 | 2022vs2025雷达图 | `国家线_雷达图对比.html` | 雷达图 |
| 6 | 各省报名分布地图 | `省份_考研报名地图.html` | Scattergeo气泡地图 |
| 7 | 985高校招生排行榜 | `985高校_招生规模排行榜.html` | 横向棒棒糖图 |
| 8 | 推免与统考结构 | `985高校_推免与统考结构.html` | 堆叠柱状+折线 |
| 9 | 报名人数预测 | `趋势预测_报名人数.html` | 线性回归+置信区间 |

---

## 🔧 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| 数据处理 | Pandas, NumPy | 数据清洗、透视、聚合 |
| 可视化 | Plotly 6.6 (Express + Graph Objects) | 交互式图表生成 |
| Web应用 | Streamlit 1.55 | Dashboard 构建 |
| 机器学习 | scikit-learn | 线性回归预测模型 |
| 文档生成 | python-docx | Word论文自动生成 |
| 图像导出 | Kaleido | PNG静态截图 |
| 设计系统 | EB Garamond + 暖色活版印刷 | 字体排版与视觉风格 |
| 布局模版 | CSS Grid + Flexbox + 自定义CSS | 网页排版优化参照 |

---

## 🎨 设计模版说明

`模版/` 文件夹包含 5 个完整的网页排版模版，用于 Streamlit 应用的视觉升级参照：

| 模版 | 布局方式 | 适用场景 |
|------|---------|---------|
| **W01** 编辑特辑 | 非对称单栏 + 首字下沉 | 报告封面、专题页 |
| **W02** 非对称卡片 | CSS Grid 3列 + 阶梯高度 | KPI 仪表板、数据看板 |
| **W03** 叙事滚动 | 长滚动章节 + sticky导航 | 数据故事、分析报告 |
| **W04** 排印仪表板 | 3栏网格 (KPI+图表+注释) | 监控面板、Dashboard |
| **W05** 画廊瀑布 | CSS Grid 不规则网格 | 图表集锦、作品展示 |

```bash
# 生成全部模版网页
python 模版/scripts/template_w01_editorial.py
python 模版/scripts/template_w02_asymmetric_cards.py
python 模版/scripts/template_w03_narrative_scroll.py
python 模版/scripts/template_w04_typographic_dashboard.py
python 模版/scripts/template_w05_gallery_masonry.py
```

---

## 📚 数据来源

- 教育部官网 (www.moe.gov.cn)
- 中国研究生招生信息网 (yz.chsi.com.cn)
- 国家统计局 (data.stats.gov.cn)
- 各省教育考试院官网
- 各985高校研究生院官网

---

## ⚠️ 已知问题与解决方案

| 问题 | 解决方案 |
|------|----------|
| Windows SSL/Tornado 兼容性 | 使用 `python run_streamlit.py` 启动 |
| 中文省份名 Choropleth 不识别 | 改用 Scattergeo 气泡地图 + 省会坐标 |
| Plotly subplot fill='tozeroy' 异常 | 改用 fill='toself' + 自定义基准线 |
| Plotly yaxis title_font 属性报错 | 使用 `title_font` (下划线) 而非 `titlefont` |

---

© 2026 王传康 · 数据可视化课程作业 · 暖色活版印刷风格
