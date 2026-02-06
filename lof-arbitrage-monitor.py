#!/usr/bin/env python3
"""
LOF 套利监控工具
监控 LOF 的折价率和溢价率，发现套利机会
"""

import json
import time
import subprocess
from datetime import datetime
from typing import Dict, List, Optional
import re

def run_agent_browser(cmd: str) -> str:
    """运行 agent-browser 命令并返回输出"""
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True,
        timeout=60
    )
    return result.stdout

def get_lof_data() -> Optional[List[Dict]]:
    """从集思录获取 LOF 数据"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 正在获取 LOF 数据...")

    # 打开集思录 LOF 页面
    run_agent_browser("agent-browser open 'https://www.jisilu.cn/data/lof/#stock'")

    # 获取页面内容
    time.sleep(3)  # 等待页面加载
    output = run_agent_browser("agent-browser get text body")

    if not output:
        print("错误：无法获取页面内容")
        return None

    # 解析数据
    lof_data = []
    lines = output.split('\n')

    for line in lines:
        # 查找格式：代码 | 名称 | 折价率 | 价格
        if re.search(r'^\d{6}$', line):
            # 提取相关信息
            if '|' in line or '%' in line:
                lof_data.append({'raw': line})

    return lof_data

def parse_lof_line(line: str) -> Optional[Dict]:
    """解析单行 LOF 数据"""
    # 尝试解析常见格式
    parts = line.split('|')
    if len(parts) >= 4:
        return {
            'code': parts[0].strip(),
            'name': parts[1].strip(),
            'discount': parts[2].strip(),
            'price': parts[3].strip()
        }
    return None

def analyze_arbitrage(data: List[Dict]) -> List[Dict]:
    """分析套利机会"""
    opportunities = []

    for item in data:
        parsed = parse_lof_line(item['raw'])
        if not parsed:
            continue

        # 解析折价率
        discount_str = parsed.get('discount', '')
        if '%' not in discount_str:
            continue

        try:
            discount = float(discount_str.replace('%', ''))
        except ValueError:
            continue

        # 折价率 > 0 表示折价（买入场内，溢价卖出场外）
        # 折价率 < 0 表示溢价
        opportunity = {
            'code': parsed['code'],
            'name': parsed['name'],
            'discount': discount,
            'price': parsed.get('price', ''),
            'type': '折价' if discount > 0 else '溢价'
        }

        # 过滤：只关注折价率 > 1% 的套利机会
        if discount > 1.0:
            opportunities.append(opportunity)
            print(f"发现套利机会：{parsed['name']} ({parsed['code']}) - 折价率: {discount}%")

    # 按折价率排序
    opportunities.sort(key=lambda x: x['discount'], reverse=True)

    return opportunities

def send_notification(opportunities: List[Dict]):
    """发送套利机会通知"""
    if not opportunities:
        print("暂无显著套利机会")
        return

    message = f"🎯 发现 {len(opportunities)} 个 LOF 套利机会！\n\n"
    for i, opp in enumerate(opportunities[:5], 1):  # 只显示前5个
        message += f"{i}. {opp['name']} ({opp['code']})\n"
        message += f"   类型: {opp['type']}\n"
        message += f"   折价率: {opp['discount']}%\n"
        message += f"   价格: {opp['price']}\n\n"

    print(message)
    # 这里可以添加发送飞书通知的代码

def main():
    """主循环"""
    print("=" * 50)
    print("LOF 套利监控工具启动")
    print("=" * 50)

    while True:
        try:
            # 获取数据
            data = get_lof_data()
            if data:
                # 分析套利机会
                opportunities = analyze_arbitrage(data)
                send_notification(opportunities)

            # 等待下一次检查（每分钟检查一次）
            print(f"\n等待 60 秒后再次检查...")
            time.sleep(60)

        except KeyboardInterrupt:
            print("\n监控已停止")
            break
        except Exception as e:
            print(f"错误: {e}")
            time.sleep(60)

if __name__ == '__main__':
    main()
