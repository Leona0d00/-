#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
脚本05: 在线数据爬取 - 从研招网、教育部等公开网站获取实时数据
使用 conda 环境 class-test 运行: conda activate class-test && python 05_在线数据爬取.py
"""

import sys
import io
# Fix Windows GBK encoding issue
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import os
import re
import time
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA_DIR, exist_ok=True)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
}


def scrape_yz_chsi_news():
    """
    从研招网获取最新考研资讯
    https://yz.chsi.com.cn/kyzx/kydt/
    """
    print("\n[1] 尝试从研招网获取资讯...")
    url = "https://yz.chsi.com.cn/kyzx/kydt/"
    articles = []

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            resp.encoding = 'utf-8'
            soup = BeautifulSoup(resp.text, 'lxml')
            # 查找新闻列表
            news_items = soup.select('.news-list li, .content-list li, ul.news-list a')
            for item in news_items[:20]:
                if item.name == 'a':
                    title = item.get_text(strip=True)
                    href = item.get('href', '')
                else:
                    link_tag = item.find('a')
                    if link_tag:
                        title = link_tag.get_text(strip=True)
                        href = link_tag.get('href', '')
                    else:
                        continue
                if title and any(kw in title for kw in ['考研', '研究生', '国家线', '复试', '硕士']):
                    articles.append({"标题": title, "链接": href})

            print(f"  获取到 {len(articles)} 条相关资讯")
        else:
            print(f"  访问失败,状态码: {resp.status_code}")
    except Exception as e:
        print(f"  访问出错: {e}")

    if articles:
        df = pd.DataFrame(articles)
        df.to_csv(os.path.join(DATA_DIR, "研招网_考研资讯.csv"), index=False, encoding='utf-8-sig')
        print("  ✅ 已保存: 研招网_考研资讯.csv")

    return articles


def scrape_moe_policy():
    """
    从教育部官网获取考研相关政策文件
    https://www.moe.gov.cn/
    """
    print("\n[2] 尝试从教育部官网获取政策文件...")
    url = "https://www.moe.gov.cn/jyb_sjzl/"
    documents = []

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            resp.encoding = 'utf-8'
            soup = BeautifulSoup(resp.text, 'lxml')
            # 查找统计数据和政策文件链接
            for link in soup.find_all('a', href=True):
                title = link.get_text(strip=True)
                href = link['href']
                if title and any(kw in title for kw in ['研究生', '考研', '招生', '硕士', '统计']):
                    if not href.startswith('http'):
                        href = 'https://www.moe.gov.cn' + href
                    documents.append({"标题": title, "链接": href})

            print(f"  获取到 {len(documents)} 条相关政策文件")
        else:
            print(f"  访问失败,状态码: {resp.status_code}")
    except Exception as e:
        print(f"  访问出错: {e}")

    if documents:
        df = pd.DataFrame(documents)
        df.to_csv(os.path.join(DATA_DIR, "教育部_考研政策文件.csv"), index=False, encoding='utf-8-sig')
        print("  ✅ 已保存: 教育部_考研政策文件.csv")

    return documents


def scrape_china_education_online():
    """
    从中国教育在线获取考研数据
    https://www.eol.cn/
    """
    print("\n[3] 尝试从中国教育在线获取考研相关数据...")
    urls = [
        "https://kaoyan.eol.cn/",
        "https://www.eol.cn/e_ky/zt/common/bmrk/",
    ]

    all_info = []
    for url in urls:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                resp.encoding = 'utf-8'
                soup = BeautifulSoup(resp.text, 'lxml')
                # 提取可能包含数据的表格和列表
                for tag in soup.find_all(['table', 'ul', 'ol']):
                    text = tag.get_text(strip=True)[:500]
                    if any(kw in text for kw in ['报名', '人数', '录取', '国家线', '2024', '2025']):
                        all_info.append({
                            "来源": url,
                            "标签": tag.name,
                            "内容摘要": text
                        })

            time.sleep(1)  # 礼貌等待
        except Exception as e:
            print(f"  访问 {url} 出错: {e}")

    print(f"  获取到 {len(all_info)} 条相关信息")

    if all_info:
        df = pd.DataFrame(all_info)
        df.to_csv(os.path.join(DATA_DIR, "中国教育在线_考研相关数据.csv"), index=False, encoding='utf-8-sig')
        print("  ✅ 已保存: 中国教育在线_考研相关数据.csv")

    return all_info


def scrape_national_statistics():
    """
    从国家统计局获取研究生教育相关数据
    http://www.stats.gov.cn/
    """
    print("\n[4] 尝试从国家统计局获取教育统计数据...")
    url = "https://data.stats.gov.cn/easyquery.htm"
    params = {
        'm': 'QueryData',
        'dbcode': 'fsnd',
        'rowcode': 'reg',
        'colcode': 'sj',
        'wds': '[]',
        'dfwds': '[{"wdcode":"zb","valuecode":"A0M0201"}]',  # 研究生招生数指标
    }

    stat_data = []
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            stat_data.append({
                "来源": "国家统计局公开数据API",
                "指标": "研究生招生相关",
                "状态": "API访问成功",
                "返回记录数": len(data.get("returndata", {}).get("datanodes", [])) if "returndata" in data else 0
            })
            print(f"  国家统计局API访问成功")
        else:
            print(f"  国家统计局API访问失败,状态码: {resp.status_code}")
    except Exception as e:
        print(f"  访问出错: {e}")
        # 尝试备用方案
        try:
            alt_url = "http://www.stats.gov.cn/sj/ndsj/"
            resp = requests.get(alt_url, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'lxml')
                for link in soup.find_all('a', href=True):
                    title = link.get_text(strip=True)
                    if '教育' in title and any(y in title for y in ['2022', '2023', '2024']):
                        stat_data.append({"来源": "国家统计局统计年鉴", "标题": title, "链接": link['href']})
                print(f"  从统计年鉴页面获取到 {len(stat_data)} 条相关链接")
        except Exception as e2:
            print(f"  备用方案也失败: {e2}")

    if stat_data:
        df = pd.DataFrame(stat_data)
        df.to_csv(os.path.join(DATA_DIR, "国家统计局_教育数据.csv"), index=False, encoding='utf-8-sig')
        print("  ✅ 已保存: 国家统计局_教育数据.csv")

    return stat_data


def compile_data_sources():
    """
    整理所有数据源信息
    """
    sources = {
        "数据收集时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "数据源列表": [
            {
                "名称": "教育部官网",
                "网址": "https://www.moe.gov.cn",
                "数据类型": "政策文件、统计公报",
                "可靠性": "官方权威"
            },
            {
                "名称": "中国研究生招生信息网(研招网)",
                "网址": "https://yz.chsi.com.cn",
                "数据类型": "国家线、招生简章、报名信息",
                "可靠性": "官方权威"
            },
            {
                "名称": "国家统计局",
                "网址": "https://data.stats.gov.cn",
                "数据类型": "教育统计数据、研究生招生数",
                "可靠性": "官方权威"
            },
            {
                "名称": "中国教育在线",
                "网址": "https://www.eol.cn",
                "数据类型": "考研数据分析、趋势报告",
                "可靠性": "较高"
            },
            {
                "名称": "各省教育考试院官网",
                "网址": "各省份独立网址",
                "数据类型": "各省考研报名数据",
                "可靠性": "官方权威"
            },
            {
                "名称": "各高校研究生院官网",
                "网址": "各高校独立网址",
                "数据类型": "招生简章、拟录取名单",
                "可靠性": "官方权威"
            },
        ],
        "已收集的数据集": [
            "全国考研报名人数 (2022-2025)",
            "全国研究生录取人数 (2022-2025)",
            "考研报录比分析 (2022-2025)",
            "学术学位与专业学位招生比例 (2022-2025)",
            "考研国家线 - 各学科门类 (2022-2025)",
            "各省份考研报名人数 (2022-2025)",
            "985高校硕士招生数据 (2022-2025)",
            "各高校招生结构与推免比例 (2022-2025)",
        ]
    }

    with open(os.path.join(DATA_DIR, "数据源说明.json"), 'w', encoding='utf-8') as f:
        json.dump(sources, f, ensure_ascii=False, indent=2)
    print("\n✅ 已保存: 数据源说明.json")


if __name__ == "__main__":
    print("=" * 60)
    print("在线数据爬取 - 考研相关数据")
    print(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # 执行爬取任务
    articles = scrape_yz_chsi_news()
    documents = scrape_moe_policy()
    eol_info = scrape_china_education_online()
    stat_data = scrape_national_statistics()

    # 整理数据源说明
    compile_data_sources()

    print("\n" + "=" * 60)
    print("在线数据爬取完成!")
    print("=" * 60)
