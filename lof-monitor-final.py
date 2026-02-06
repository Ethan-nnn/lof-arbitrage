#!/usr/bin/env python3
"""
LOF 套利监控工具 - 最终版
监控 LOF 的折价率和溢价率，绝对值大于 1% 即发送通知
"""

import subprocess
import json
from datetime import datetime

def run_agent_browser(cmd: str) -> str:
    """运行 agent-browser 命令"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return result.stdout

def get_lof_opportunities():
    """从集思录获取 LOF 套利机会"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 获取 LOF 数据...")

    # 打开集思录
    run_agent_browser("agent-browser open 'https://www.jisilu.cn/data/lof/'")

    # 等待页面加载
    import time
    time.sleep(2)

    # 获取套利机会
    js_code = """
    const data = [];
    document.querySelectorAll('tr').forEach(tr => {
      const cells = tr.querySelectorAll('td');
      if (cells.length >= 15) {
        const code = cells[0]?.textContent?.trim();
        if (code?.match(/^\\d{6}$/)) {
          const discount = cells[14]?.textContent?.trim();
          if (discount && discount !== '-') {
            const rate = parseFloat(discount);
            if (!isNaN(rate) && Math.abs(rate) >= 1.0) {
              data.push({
                code: code,
                name: cells[1]?.textContent?.trim(),
                price: cells[2]?.textContent?.trim(),
                discount: discount,
                rate: rate,
                type: rate > 0 ? '折价' : '溢价',
                net_value: cells[8]?.textContent?.trim(),
                estimate_value: cells[12]?.textContent?.trim()
              });
            }
          }
        }
      }
    });
    JSON.stringify(data.slice(0, 20));
    """

    output = run_agent_browser(f"agent-browser eval '{js_code}'")

    if not output:
        print("未找到套利机会")
        return None

    try:
        data = json.loads(output)
        if data:
            print(f"发现 {len(data)} 个套利机会")
        return data
    except json.JSONDecodeError:
        print("数据解析错误")
        return None

def format_message(opportunities):
    """格式化通知消息"""
    if not opportunities:
        return "无显著套利机会（|折价率| < 1%）"

    # 分类
    discount = [op for op in opportunities if op['rate'] > 0]
    premium = [op for op in opportunities if op['rate'] < 0]

    message = f"🎯 LOF 套利机会通知\n"
    message += f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

    if discount:
        message += f"📉 折价机会（买入场内）:\n"
        for i, op in enumerate(discount[:10], 1):
            message += f"  {i}. {op['name']} ({op['code']})\n"
            message += f"     现价: {op['price']}, 净值: {op['net_value']}\n"
            message += f"     折价率: {op['discount']}\n\n"

    if premium:
        message += f"📈 溢价机会（卖出场内）:\n"
        for i, op in enumerate(premium[:10], 1):
            message += f"  {i}. {op['name']} ({op['code']})\n"
            message += f"     现价: {op['price']}, 净值: {op['net_value']}\n"
            message += f"     溢价率: {op['discount']}\n\n"

    message += "---\n"
    message += "⚠️ 注意：集思录数据主要为 T-1 估值，实时估值仅在 A 股盘中更新\n"
    message += "监控频率：每 10 分钟检查一次"

    return message

def main():
    """主函数"""
    print("=" * 50)
    print("LOF 套利监控（最终版）")
    print("=" * 50)

    # 获取套利机会
    opportunities = get_lof_opportunities()

    # 格式化并输出
    message = format_message(opportunities)

    print("\n" + "=" * 50)
    print(message)
    print("=" * 50 + "\n")

    # TODO: 发送飞书通知
    # send_feishu(message)

if __name__ == '__main__':
    main()
