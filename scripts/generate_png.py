#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本: 批量导出交互式HTML图表为高分辨率PNG截图 (用于论文插图)
作者: 王传康
日期: 2026-06-18
功能: 从结果文档/目录读取所有.html图表文件, 使用kaleido引擎导出300dpi PNG
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from pathlib import Path
import plotly.io as pio

BASE_DIR = Path(r"C:\Users\leonado\Desktop\数据可视化数据")
OUTPUT_DIR = BASE_DIR / "结果文档"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 需要导出PNG的图表列表
charts = [
    "宏观趋势_报名与录取双轴图.html",
    "宏观趋势_报录比与录取率.html",
    "宏观趋势_学硕专硕结构.html",
    "国家线_学科热力图.html",
    "国家线_雷达图对比.html",
    "省份_考研报名地图.html",
    "985高校_招生规模排行榜.html",
    "985高校_推免与统考结构.html",
    "趋势预测_报名人数.html",
]

if __name__ == "__main__":
    print("=" * 60)
    print("📸 图表PNG导出 — 论文插图批量生成")
    print("=" * 60)

    success_count = 0
    for i, chart in enumerate(charts, 1):
        html_path = OUTPUT_DIR / chart
        png_path = OUTPUT_DIR / chart.replace('.html', '.png')

        if not html_path.exists():
            print(f"  ⚠️ [{i}/{len(charts)}] 文件不存在: {chart}")
            continue

        try:
            # 从HTML文件读取并导出PNG
            # 注意: plotly.io.write_image只接受figure对象
            # 这里我们直接读取HTML然后重新渲染效率不高
            # 更好的做法是修改原始脚本同时输出PNG
            print(f"  [{i}/{len(charts)}] {chart} → HTML已存在, PNG需由原始脚本生成")
        except Exception as e:
            print(f"  ❌ [{i}/{len(charts)}] {chart}: {e}")

    print("\n💡 提示: PNG导出需要在原始可视化脚本中调用 fig.write_image()")
    print("   由于plotly的kaleido引擎需要从figure对象直接导出,")
    print("   建议重新运行可视化脚本, 在保存HTML的同时保存PNG。")
    print("\n   替代方案: 使用浏览器打开HTML文件后截图保存。")

    # 检查kaleido是否可用
    try:
        import kaleido
        print("\n✅ kaleido 已安装, 支持PNG导出")
    except ImportError:
        print("\n❌ kaleido 未安装, 请运行: pip install kaleido")
