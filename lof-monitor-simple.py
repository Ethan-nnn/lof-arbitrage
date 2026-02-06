#!/usr/bin/env python3
"""
LOF 套利监控工具 - 精简版
消息格式优化，避免被飞书截断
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
    
    return False

def run_agent_browser(cmd: str) -> str:
    """运行 agent-browser 命令"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return result.stdout

def get_lof_opportunities():
    """从集思录获取 LOF 套利机会"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 获取 LOF 数据...")

    # 打开集思录
    run_agent_browser("agent-browser open 'https://www.jisilu.cn/data/lof/'")
    
    # 等待页面加载
    import time as t
    t.sleep(2)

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
        return None

    try:
        data = json.loads(output)
        return data
    except json.JSONDecodeError:
        return None

def format_message(opportunities):
    """格式化通知消息 - 精简版"""
    if not opportunities:
        return "LOF无套利机会"

    # 分类
    discount = [op for op in opportunities if op['rate'] > 0]
    premium = [op for op in opportunities if op['rate'] < 0]

    message = f"🎯 LOF套利 {datetime.now().strftime('%H:%M')}\n"
    
    if discount:
        message += f"折价(买):"
        for op in discount[:5]:
            message += f"\n{op['name']} {op['code']} {op['discount']}"
    
    if premium:
        message += f"\n溢价(卖):"
        for op in premium[:5]:
            message += f"\n{op['name']} {op['code']} {op['discount']}"
    
    return message

def main():
    """主函数"""
    now = datetime.now()
    
    # 检查是否应该执行
    if not should_check():
        print(f"[{now.strftime('%H:%M:%S')}] 非监控时段，跳过")
        return
    
    # 获取套利机会
    opportunities = get_lof_opportunities()
    
    # 格式化并输出
    if opportunities:
        message = format_message(opportunities)
        print("\n" + "=" * 40)
        print(message)
        print("=" * 40)
        
        # TODO: 发送飞书通知
        # send_feishu(message)
    else:
        print("无套利机会")

if __name__ == '__main__':
    main()
