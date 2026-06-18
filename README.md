# 📊 考研数据可视化分析平台 (2022-2025)

**课程**: 数据可视化课程论文  
**作者**: 王传康 | **学号**: 24211870206 | **班级**: 24大数据2班  

---

## 🎯 核心问题

**考研热度是否在降温？** —— 基于2022-2025年全国考研数据的多维度交互式可视化分析。

---

## 📁 项目结构

```
数据可视化数据/
├── run_streamlit.py              # ⚠️ Streamlit 安全启动器 (必须使用!)
├── README.md                     # 本文件
├── Bug.txt                       # 问题追踪记录
├── 数据可视化大作业模板.doc        # 论文模板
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
│   └── ... (共24个CSV/JSON文件)
│
├── scripts/                      # Python 脚本 (11个)
│   ├── 01_全国考研报名录取数据.py      # 数据采集: 报名/录取/报录比
│   ├── 02_考研国家线数据.py           # 数据采集: 国家分数线
│   ├── 03_各省考研报名数据.py          # 数据采集: 各省报名
│   ├── 04_高校招生数据.py             # 数据采集: 985高校招生
│   ├── 05_在线数据爬取.py             # 数据采集: 研招网/教育部爬虫
│   ├── macro_trends.py               # 可视化: 宏观趋势 (3张图表)
│   ├── score_lines.py                # 可视化: 国家线分析 (2张图表)
│   ├── province_university.py        # 可视化: 省份+高校 (3张图表)
│   ├── trend_prediction.py           # 可视化: 趋势预测模型
│   ├── app.py                        # Web应用: Streamlit Dashboard
│   ├── generate_paper.py             # 文档生成: Word论文
│   └── generate_png.py               # 辅助工具: PNG批量导出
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

由于 Windows 环境下 Tornado/SSL 证书存在兼容性问题，**严禁**直接使用 `streamlit run` 启动应用:

```bash
# ❌ 错误方式 — 会因 SSL 证书错误而崩溃
streamlit run scripts/app.py

# ✅ 正确方式 — 使用项目根目录下的安全启动器
python run_streamlit.py
```

`run_streamlit.py` 在导入 Streamlit 之前会自动完成 SSL 兼容性补丁，确保应用在 Windows 上正常运行。

启动后浏览器访问: **http://localhost:8501**

---

### ☁️ Streamlit Community Cloud 部署

本项目已配置为可直接部署到 [Streamlit Community Cloud](https://share.streamlit.io/)：

**部署步骤**:
1. 将项目推送到 GitHub 仓库
2. 访问 [share.streamlit.io](https://share.streamlit.io/) → "New app"
3. 选择仓库，Main file path = `app.py`
4. 点击 "Deploy!" — 自动安装 `requirements.txt` 依赖

> **说明**: 云端运行于 Linux 环境，无 Windows SSL 问题。`app.py` 中的 SSL 补丁仅在 `sys.platform == 'win32'` 时激活。

---

### 生成可视化图表

```bash
# 独立运行各可视化脚本 (生成 HTML + PNG)
python scripts/macro_trends.py
python scripts/score_lines.py
python scripts/province_university.py
python scripts/trend_prediction.py
```

### 生成论文文档

```bash
python scripts/generate_paper.py
# 输出: 结果文档/数据可视化课程论文_王传康.docx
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

## 📝 论文结构

```
摘要 (300字, 4关键词)
1 引言
  1.1 课题背景与意义
  1.2 本课题的主要研究内容
  1.3 论文组织结构
2 数据采集与预处理
  2.1 数据采集
  2.2 数据预处理
3 数据分析与可视化
  3.1 描述性统计分析
  3.2 数据建模 — 报名人数趋势预测
  3.3 案例分析结果与讨论
4 基于Streamlit的交互式Web应用设计与开发
  4.1 应用设计框架
  4.2 应用开发与实现
5 总结与展望
参考文献 (14篇)
附件1 程序代码 (11个脚本说明)
```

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

---

© 2026 王传康 · 数据可视化课程作业
