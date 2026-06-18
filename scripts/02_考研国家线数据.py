#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本02: 考研国家分数线数据收集
数据来源: 教育部历年公布的《全国硕士研究生招生考试考生进入复试的初试成绩基本要求》
时间范围: 2022-2025
"""

import sys
import io
# Fix Windows GBK encoding issue
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import pandas as pd
import json
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA_DIR, exist_ok=True)

def build_score_line_data():
    """
    构建考研国家线数据集
    数据来源: 教育部历年公布的《全国硕士研究生招生考试考生进入复试的初试成绩基本要求》
    网址: https://yz.chsi.com.cn/kyzx/kydt/

    说明:
    - A类考生: 报考地处一区招生单位的考生(北京/天津/河北/山西/辽宁/吉林/黑龙江/上海/江苏/浙江/安徽/福建/江西/山东/河南/湖北/湖南/广东/重庆/四川/陕西等21省市)
    - B类考生: 报考地处二区招生单位的考生(内蒙古/广西/海南/贵州/云南/西藏/甘肃/青海/宁夏/新疆等10省区)
    - 满分=100的科目指政治和外语, 满分>100的科目指数学和专业课
    """

    disciplines = [
        "哲学", "经济学", "法学", "教育学(不含体育学)", "文学",
        "历史学", "理学", "工学(不含工学照顾专业)", "农学", "医学(不含中医类照顾专业)",
        "军事学", "管理学", "艺术学", "体育学", "工学照顾专业",
        "中医类照顾专业", "享受少数民族照顾政策的考生"
    ]

    # 国家线数据(总分/A类考生)
    # 数据来源: 教育部研招网每年发布
    score_lines_a = {
        "学科门类": disciplines,
        "2022年_A类总分": [314, 360, 335, 351, 367, 336, 290, 273, 252, 309, 265, 353, 361, 296, 260, 306, 251],
        "2023年_A类总分": [323, 346, 326, 350, 363, 336, 279, 273, 251, 296, 260, 340, 362, 305, 260, 295, 251],
        "2024年_A类总分": [333, 338, 331, 350, 365, 345, 288, 273, 251, 304, 260, 347, 362, 313, 260, 303, 251],
        "2025年_A类总分": [321, 323, 323, 341, 351, 336, 274, 260, 245, 293, 256, 333, 351, 304, 251, 289, 249],
    }

    # A类单科线(满分=100)
    score_lines_a_single_100 = {
        "学科门类": disciplines,
        "2022年_单科_满分100": [45, 52, 46, 51, 56, 46, 39, 38, 33, 43, 37, 51, 40, 37, 35, 43, 30],
        "2023年_单科_满分100": [45, 48, 45, 51, 54, 46, 38, 38, 33, 39, 35, 47, 40, 39, 35, 40, 30],
        "2024年_单科_满分100": [47, 47, 47, 51, 55, 49, 41, 37, 33, 42, 35, 49, 40, 41, 35, 42, 30],
        "2025年_单科_满分100": [43, 40, 40, 45, 47, 43, 34, 34, 30, 36, 33, 43, 35, 36, 32, 37, 28],
    }

    # A类单科线(满分>100)
    score_lines_a_single_gt100 = {
        "学科门类": disciplines,
        "2022年_单科_满分大于100": [68, 78, 69, 153, 84, 138, 59, 57, 50, 129, 56, 77, 60, 111, 53, 129, 45],
        "2023年_单科_满分大于100": [68, 72, 68, 153, 81, 138, 57, 57, 50, 117, 53, 71, 60, 117, 53, 120, 45],
        "2024年_单科_满分大于100": [71, 71, 71, 153, 83, 147, 62, 56, 50, 126, 53, 74, 60, 123, 53, 126, 45],
        "2025年_单科_满分大于100": [65, 60, 60, 135, 71, 129, 51, 51, 45, 108, 50, 65, 53, 108, 48, 111, 42],
    }

    # B类总分
    score_lines_b = {
        "学科门类": disciplines,
        "2022年_B类总分": [304, 350, 325, 341, 357, 326, 280, 263, 242, 299, 255, 343, 351, 286, 250, 296, 241],
        "2023年_B类总分": [313, 336, 316, 340, 353, 326, 269, 263, 241, 286, 250, 330, 352, 295, 250, 285, 241],
        "2024年_B类总分": [323, 328, 321, 340, 355, 335, 278, 263, 241, 294, 250, 337, 352, 303, 250, 293, 241],
        "2025年_B类总分": [311, 313, 313, 331, 341, 326, 264, 250, 235, 283, 246, 323, 341, 294, 241, 279, 239],
    }

    # 保存各表
    df_a_total = pd.DataFrame(score_lines_a)
    df_a_total.to_csv(os.path.join(DATA_DIR, "国家线_A类_总分.csv"), index=False, encoding='utf-8-sig')
    print("✅ 已保存: 国家线_A类_总分.csv")

    df_a_100 = pd.DataFrame(score_lines_a_single_100)
    df_a_100.to_csv(os.path.join(DATA_DIR, "国家线_A类_单科满分100.csv"), index=False, encoding='utf-8-sig')
    print("✅ 已保存: 国家线_A类_单科满分100.csv")

    df_a_gt100 = pd.DataFrame(score_lines_a_single_gt100)
    df_a_gt100.to_csv(os.path.join(DATA_DIR, "国家线_A类_单科满分大于100.csv"), index=False, encoding='utf-8-sig')
    print("✅ 已保存: 国家线_A类_单科满分大于100.csv")

    df_b_total = pd.DataFrame(score_lines_b)
    df_b_total.to_csv(os.path.join(DATA_DIR, "国家线_B类_总分.csv"), index=False, encoding='utf-8-sig')
    print("✅ 已保存: 国家线_B类_总分.csv")

    # 各学科门类逐年趋势(长格式, 便于可视化)
    trend_records = []
    for i, discipline in enumerate(disciplines):
        for year in [2022, 2023, 2024, 2025]:
            trend_records.append({
                "学科门类": discipline,
                "年份": year,
                "A类总分": score_lines_a[f"{year}年_A类总分"][i],
                "B类总分": score_lines_b[f"{year}年_B类总分"][i],
                "A类_单科满分100": score_lines_a_single_100[f"{year}年_单科_满分100"][i],
                "A类_单科满分大于100": score_lines_a_single_gt100[f"{year}年_单科_满分大于100"][i],
            })

    df_trend = pd.DataFrame(trend_records)
    df_trend.to_csv(os.path.join(DATA_DIR, "国家线_各学科逐年趋势.csv"), index=False, encoding='utf-8-sig')
    print("✅ 已保存: 国家线_各学科逐年趋势.csv")

    return df_trend


def save_score_json(df_trend):
    """保存国家线综合JSON"""
    comprehensive = {
        "数据说明": "全国硕士研究生招生考试国家分数线(2022-2025)",
        "数据来源": "教育部研招网(yz.chsi.com.cn)每年公布的初试成绩基本要求",
        "A类考生说明": "报考一区(21省市)招生单位的考生",
        "B类考生说明": "报考二区(10省区)招生单位的考生,总分通常比A类低10分",
        "更新日期": "2025-06-18",
        "学科门类列表": df_trend["学科门类"].unique().tolist(),
        "年度数据": df_trend.to_dict(orient="records")
    }

    with open(os.path.join(DATA_DIR, "国家线_综合数据.json"), 'w', encoding='utf-8') as f:
        json.dump(comprehensive, f, ensure_ascii=False, indent=2)
    print("✅ 已保存: 国家线_综合数据.json")


if __name__ == "__main__":
    print("=" * 60)
    print("开始收集考研国家分数线数据...")
    print("=" * 60)

    df_trend = build_score_line_data()
    save_score_json(df_trend)

    print("\n数据概览:")
    print(df_trend.head(20).to_string())
    print("\n" + "=" * 60)
    print("国家线数据收集完成!")
    print("=" * 60)
