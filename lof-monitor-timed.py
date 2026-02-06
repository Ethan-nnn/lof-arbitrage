#!/usr/bin/env python3
"""
LOF 套利监控工具 - 分时段版
监控时间：
- 9:00 - 14:00：每 30 分钟一次
- 14:00 - 15:00：每 10 分钟一次
其他时间不监控
"""

import subprocess
import json
from datetime import datetime, time

def should_check():
    """判断当前时间是否应该检查"""
    now = datetime.now()
    current_time = now.time()
    
    # 9:00 - 14:00：每 30 分钟一次（整点或半点）
    if time(9, 0) <= current_time < time(14, 0):
        minute = now.minute
        return minute == 0 or minute == 30
    
    # 14:00 - 15:00：每 10 分钟一次
    elif time(14, 0) <= current_time < time(15, 0):
        return True
    
    # 其他时间不检查
    else:
        return False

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
    const rows=[];
document.querySelectorAll('tr').forEach(function(tr){
  var cs=tr.querySelectorAll('td');
  if(cs.length>=15){
    var c=cs[0].textContent.trim();
    if(c.match(/^\\d{6}$/)){
      var d=cs[14].textContent.trim();
      if(d&&d!=='-'){
        var r=parseFloat(d);
        if(!isNaN(r)&&Math.abs(r)>=1.0){
          rows.push({
            code:c,
            name:cs[1].textContent.trim(),
            price:cs[2].textContent.trim(),
            discount:d,
            rate:r,
            type:r>0?'折价':'溢价'
          });
        }
      }
    }
  }
});
JSON.stringify(rows.slice(0,20));
    """

    output = run_agent_browser(f"agent-browser eval '{js_code}'")

    if not output or output == '[]':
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
            message += f"     现价: {op['price']}\n"
            message += f"     折价率: {op['discount']}\n\n"

    if premium:
        message += f"📈 溢价机会（卖出场内）:\n"
        for i, op in enumerate(premium[:10], 1):
            message += f"  {i}. {op['name']} ({op['code']})\n"
            message += f"     现价: {op['price']}\n"
            message += f"     溢价率: {op['discount']}\n\n"

    message += "---\n"
    message += f"监控时间：{get_monitor_time_description()}\n"
    message += "注意：集思录数据主要为 T-1 估值，实时估值仅在 A 股盘中更新"

    return message

def get_monitor_time_description():
    """获取当前监控时间描述"""
    now = datetime.now()
    current_time = now.time()
    
    if time(9, 0) <= current_time < time(14, 0):
        return "9:00-14:00 段（每 30 分钟）"
    elif time(14, 0) <= current_time < time(15, 0):
        return "14:00-15:00 段（每 10 分钟）"
    else:
        return "非交易时段"

def main():
    """主函数"""
    print("=" * 50)
    print("LOF 套利监控（分时段版）")
    print("=" * 50)
    
    now = datetime.now()
    print(f"当前时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"监控描述: {get_monitor_time_description()}")
    
    # 检查是否应该执行
    if not should_check():
        print("\n当前时间不在监控时段内，跳过检查")
        print("监控时段：")
        print("  - 9:00 - 14:00：每 30 分钟（整点或半点）")
        print("  - 14:00 - 15:00：每 10 分钟")
        return
    
    print("✓ 开始检查...")
    
    # 获取套利机会
    opportunities = get_lof_opportunities()

    # 格式化并输出
    if opportunities:
        message = format_message(opportunities)
        
        print("\n" + "=" * 50)
        print(message)
        print("=" * 50 + "\n")
    else:
        print("\n" + "=" * 50)
        print("无显著套利机会")
        print("=" * 50 + "\n")

if __name__ == '__main__':
    main()
