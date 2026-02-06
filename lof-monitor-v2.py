#!/usr/bin/env python3
"""
LOF 套利监控工具（改进版）
监控 LOF 的折价率和溢价率，找到套利机会
支持同时监测折价和溢价
"""

import json
import subprocess
import re
import time
from datetime import datetime
from typing import Dict, List, Optional

class LOFMonitor:
    """LOF 监控器"""

    def __init__(self):
        self.agent_browser_cmd = "agent-browser"

    def run_agent_browser(self, cmd: str) -> Optional[str]:
        """运行 agent-browser 命令"""
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=60
            )
            return result.stdout
        except Exception as e:
            print(f"命令执行错误: {e}")
            return None

    def get_lof_data(self) -> Optional[List[Dict]]:
        """从集思录获取 LOF 数据"""
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 获取 LOF 数据...")

        # 打开集思录
        self.run_agent_browser(f"{self.agent_browser_cmd} open 'https://www.jisilu.cn/data/lof/'")
        time.sleep(3)  # 等待页面加载

        # 使用 JavaScript 提取数据
        js_code = """
        const rows = [];
        document.querySelectorAll('table tr').forEach(tr => {
            const cells = tr.querySelectorAll('td');
            if (cells.length >= 15) {
                const getText = (i) => cells[i]?.textContent.trim() || '';
                const code = getText(0);
                if (code.match(/^\\d{6}$/)) {
                    rows.push({
                        code: code,
                        name: getText(1),
                        price: getText(2),
                        price_change: getText(3),
                        net_value: getText(8),
                        estimate_value: getText(12),
                        estimate_change: getText(13),
                        discount_rate: getText(14)
                    });
                }
            }
        });
        JSON.stringify(rows.slice(0, 50));
        """

        output = self.run_agent_browser(f"{self.agent_browser_cmd} eval '{js_code}'")

        if not output:
            print("错误：无法获取数据")
            return None

        try:
            # 解析 JSON 输出
            data = json.loads(output)
            return data
        except json.JSONDecodeError:
            print(f"数据解析错误: {output[:200]}")
            return None

    def parse_discount_rate(self, rate_str: str) -> Optional[float]:
        """解析折价率/溢价率"""
        if not rate_str:
            return None

        # 移除百分号和空格
        rate_str = rate_str.replace('%', '').replace('-', '').strip()

        try:
            rate = float(rate_str)
            # 判断是折价还是溢价（根据是否是负值）
            is_discount = rate_str.startswith('-')
            return {
                'value': rate,
                'is_discount': is_discount,
                'display': rate_str
            }
        except ValueError:
            return None

    def analyze_opportunities(self, data: List[Dict]) -> List[Dict]:
        """分析套利机会"""
        opportunities = []

        for item in data:
            # 解析折价率
            parsed = self.parse_discount_rate(item.get('discount_rate', ''))
            if not parsed:
                continue

            # 绝对值大于 1% 即触发通知
            if abs(parsed['value']) >= 1.0:
                opportunity = {
                    'code': item['code'],
                    'name': item['name'],
                    'price': item.get('price', ''),
                    'net_value': item.get('net_value', ''),
                    'estimate_value': item.get('estimate_value', ''),
                    'discount_value': parsed['value'],
                    'is_discount': parsed['is_discount'],
                    'discount_display': parsed['display']
                }

                opportunities.append(opportunity)

                # 按类型分类
                type_str = '折价' if parsed['is_discount'] else '溢价'
                print(f"发现{type_str}：{item['name']} ({item['code']}) - {parsed['display']}")

        # 按折价率绝对值排序
        opportunities.sort(key=lambda x: abs(x['discount_value']), reverse=True)

        return opportunities

    def format_message(self, opportunities: List[Dict]) -> str:
        """格式化通知消息"""
        if not opportunities:
            return "无显著套利机会"

        # 分类显示
        discount = [op for op in opportunities if op['is_discount']]
        premium = [op for op in opportunities if not op['is_discount']]

        message = f"🎯 LOF 套利机会通知\n"
        message += f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        if discount:
            message += f"📉 折价机会（买入场内）:\n"
            for i, op in enumerate(discount[:5], 1):  # 最多显示5个
                message += f"  {i}. {op['name']} ({op['code']})\n"
                message += f"     现价: {op['price']}, 净值: {op['net_value']}\n"
                message += f"     折价率: {op['discount_display']}\n\n"

        if premium:
            message += f"📈 溢价机会（卖出场内）:\n"
            for i, op in enumerate(premium[:5], 1):
                message += f"  {i}. {op['name']} ({op['code']})\n"
                message += f"     现价: {op['price']}, 净值: {op['net_value']}\n"
                message += f"     溢价率: {op['discount_display']}\n\n"

        return message

    def send_notification(self, opportunities: List[Dict]):
        """发送通知"""
        message = self.format_message(opportunities)
        print("\n" + "=" * 50)
        print(message)
        print("=" * 50 + "\n")

        # TODO: 添加飞书通知
        # self.send_feishu(message)

def main():
    """主函数"""
    print("=" * 50)
    print("LOF 套利监控工具（改进版）")
    print("=" * 50)

    monitor = LOFMonitor()

    # 获取数据
    data = monitor.get_lof_data()
    if data:
        # 分析机会
        opportunities = monitor.analyze_opportunities(data)
        # 发送通知
        monitor.send_notification(opportunities)
    else:
        print("获取数据失败")

if __name__ == '__main__':
    main()
