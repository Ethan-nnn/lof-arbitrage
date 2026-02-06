#!/usr/bin/env python3
"""
LOF 套利监控 - 简化版
直接使用 agent-browser 获取数据，避免复杂的 JS 解析
"""

import subprocess
import re
from datetime import datetime

def run_command(cmd):
    """运行命令"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return result.stdout

def get_lof_data():
    """从集思录获取 LOF 数据"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 获取 LOF 数据...")

    # 打开集思录
    run_command("agent-browser open 'https://www.jisilu.cn/data/lof/'")

    # 等待页面加载
    import time
    time.sleep(3)

    # 获取数据（使用 eval 执行 JS）
    js_code = """
    const data = [];
    document.querySelectorAll('table tr').forEach(tr => {
        const cells = tr.querySelectorAll('td');
        if (cells.length >= 15) {
            const getText = (i) => cells[i]?.textContent.trim() || '';
            const code = getText(0);
            if (code.match(/^\\d{6}$/)) {
                data.push({
                    code: code,
                    name: getText(1),
                    price: getText(2),
                    net_value: getText(8),
                    estimate_value: getText(12),
                    discount_rate: getText(14)
                });
            }
        }
    });
    JSON.stringify(data.slice(0, 30));
    """

    output = run_command(f"agent-browser eval '{js_code}'")

    if not output:
        print("错误：无法获取数据")
        return None

    print(f"原始数据: {output[:200]}")

    # 简化：直接用 grep 提取
    raw_data = run_command("agent-browser get text body | grep -E '^[0-9]{6}' | head -30")

    return raw_data

def parse_line(line):
    """解析单行数据"""
    parts = line.split('|')
    if len(parts) < 15:
        return None

    return {
        'code': parts[0].strip(),
        'name': parts[1].strip(),
        'price': parts[2].strip(),
        'discount_rate': parts[14].strip() if len(parts) > 14 else '',
        'net_value': parts[8].strip() if len(parts) > 8 else ''
    }

def main():
    print("=" * 50)
    print("LOF 套利监控（简化版）")
    print("=" * 50)

    # 获取数据
    raw_data = get_lof_data()

    if not raw_data:
        print("获取数据失败")
        return

    # 解析数据
    lines = raw_data.split('\n')
    opportunities = []

    for line in lines:
        parsed = parse_line(line)
        if not parsed:
            continue

        # 解析折价率
        rate_str = parsed.get('discount_rate', '')
        if '%' not in rate_str:
            continue

        # 移除百分号
        rate_str = rate_str.replace('%', '').strip()

        try:
            rate = float(rate_str)
        except ValueError:
            continue

        # 绝对值大于 1%
        if abs(rate) >= 1.0:
            type_str = '折价' if rate > 0 else '溢价'
            opp = {
                'code': parsed['code'],
                'name': parsed['name'],
                'price': parsed['price'],
                'rate': rate,
                'type': type_str
            }
            opportunities.append(opp)
            print(f"发现{type_str}：{parsed['name']} ({parsed['code']}) - {rate_str}")

    # 输出结果
    print("\n" + "=" * 50)
    print(f"共发现 {len(opportunities)} 个套利机会\n")

    if opportunities:
        for i, opp in enumerate(opportunities[:10], 1):
            print(f"{i}. {opp['name']} ({opp['code']})")
            print(f"   类型: {opp['type']}")
            print(f"   {opp['type']}率: {abs(opp['rate']):.2f}%")
            print(f"   现价: {opp['price']}")
            print()

    print("=" * 50)

if __name__ == '__main__':
    main()
