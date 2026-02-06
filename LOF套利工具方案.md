# LOF 套利工具 - 实施方案

## 目标
监控 LOF（LOF基金）的折价率和溢价率，找到合适的套利机会，确保准确性和实时性。

## 技术选型

### ✅ 任务1：浏览器自动化 - 已完成
**工具：** `agent-browser` (vercel-labs/agent-browser)

**优点：**
- 节省 token（使用 refs，避免重复 DOM 查询）
- 快速（Rust CLI + Node.js daemon）
- 免费本地运行
- 功能完整（支持所有浏览器操作）

**安装命令：**
```bash
npm install -g agent-browser
agent-browser install
```

**使用方法：**
```bash
# 1. 打开网页
agent-browser open <url>

# 2. 获取快照（含 refs）
agent-browser snapshot -i

# 3. 使用 refs 交互
agent-browser click @e1
agent-browser fill @e2 "text"

# 4. 重新快照
agent-browser snapshot -i
```

### ✅ 任务2：Mac app 操作能力 - 已探索

**发现的技能：**

1. **apple-notes** - Apple Notes 管理
2. **mactop** - Mac 系统监控
3. **macbook-optimizer** - Mac 优化工具
4. **desktop-control** - 桌面控制
5. **accessibility-toolkit** - 辅助功能工具包

**安装方法：**
```bash
npx clawhub@latest install <skill-name>
```

### 🔄 任务3：LOF 套利工具 - 进行中

## 数据源选择

### 已验证的数据源

1. **集思录 (jisilu.cn)** ✅
   - URL: `https://www.jisilu.cn/data/lof/`
   - 优点：专门的 LOF 数据网站，有折价率和溢价率
   - 状态：可访问，无需验证码

2. **雪球 (xueqiu.com)** ⚠️
   - URL: `https://xueqiu.com`
   - 优点：基金社区
   - 缺点：需要滑块验证码

3. **东方财富网 (fund.eastmoney.com)** ⚠️
   - URL: `https://fund.eastmoney.com/`
   - 状态：链接可能有变化

## 实施方案

### 方案 A：网页爬虫（推荐）
**技术栈：** Python + agent-browser

**优点：**
- 准确性高（直接从源头获取）
- 实时性强（可以持续监控）
- 免费

**步骤：**
1. 使用 agent-browser 定期访问集思录
2. 解析页面获取 LOF 数据（代码、名称、折价率、价格）
3. 过滤套利机会（折价率 > 阈值）
4. 发送通知（飞书）

**代码位置：** `lof-arbitrage-monitor.py`

### 方案 B：API 接口
如果集思录提供 API，优先使用 API：

**优点：**
- 更稳定
- 更快速
- 避免反爬

**需要调研：**
- 集思录是否有公开 API
- API 调用限制
- 费用

### 方案 C：券商 API
使用券商提供的 API：

**优点：**
- 最准确
- 最实时
- 可以直接下单

**需要调研：**
- 华泰证券、国泰君安等券商 API
- API 费用
- 开户要求

## 套利策略

### 筛选条件
1. **折价率** > 1%（根据风险偏好调整）
2. **基金规模** > 5000万（避免小基金流动性差）
3. **成交量** 正常（确保可以买卖）
4. **持仓比例** 合理（避免单一持仓过重）

### 操作流程
1. **场内买入**：用券商账户在场内买入折价的 LOF
2. **场外卖出**：在场外（如支付宝、天天基金）溢价卖出
3. **获利结算**：等待基金合并或到期，套利收益

### 风险提示
- **流动性风险**：小基金可能无法及时成交
- **市场波动**：价差可能快速消失
- **合并风险**：基金合并可能推迟
- **费用成本**：买卖手续费、管理费

## 监控频率

- **实时监控**：每 1-2 分钟检查一次
- **通知时机**：发现折价率 > 1.5% 时立即通知
- **数据验证**：定期人工验证数据准确性

## 待完成任务

1. ✅ 安装 agent-browser
2. ✅ 探索 Mac app 操作技能
3. 🔄 完善 LOF 监控脚本
4. 🔄 测试数据解析准确性
5. 🔄 设置飞书通知
6. 🔄 部署长期监控服务

## 技术挑战

1. **反爬机制**：网站可能有验证码或 IP 限制
2. **数据格式变化**：网站改版可能导致解析失败
3. **稳定性**：长时间运行的进程需要异常处理

## 下一步计划

1. 测试 `lof-arbitrage-monitor.py` 脚本
2. 优化数据解析逻辑
3. 添加飞书通知功能
4. 部署为 cron 任务或服务
5. 编写使用文档

---

**更新时间：** 2026-02-05 晚
**负责人：** 花卷 (OpenClaw AI Assistant)
