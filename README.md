# Global Macro Analysis System
# 全球宏观经济与资本流向分析系统

一个自动化的全球宏观经济分析系统，每日盘后生成投资建议报告。

## 🎯 功能特性

### 核心功能
- ✅ **多资产类别监测**: 汇率、大宗商品、贵金属、加密货币、国债、企业债
- ✅ **流动性分析**: 基于美联储资产负债表、MOVE 指数、信用利差等
- ✅ **风险情绪评估**: VIX、高收益债利差、美元/日元、铜金比、比特币动量
- ✅ **资本流向判断**: 美元资本流向分析、跨境资金流动监测
- ✅ **投资建议生成**: 基于市场体制的资产配置建议
- ✅ **自动报告生成**: HTML 和 Markdown 格式日报

### 数据源 (全部免费)
- **市场数据**: Yahoo Finance
- **经济数据**: FRED (Federal Reserve Economic Data)
- **加密货币**: CoinGecko

## 📦 安装

### 1. 克隆仓库
```bash
git clone <repository-url>
cd macro-eco
```

### 2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API keys
```

获取免费 API Key:
- FRED API: https://fred.stlouisfed.org/docs/api/api_key.html
- AlphaVantage (可选): https://www.alphavantage.co/support/#api-key

### 5. 初始化数据库
```bash
# 确保 PostgreSQL 正在运行
# 创建数据库
createdb macro_analysis

# 运行初始化
python -c "from src.data_collector.database import init_database; from config.settings import settings; init_database(settings.DATABASE_URL)"
```

## 🚀 使用

### 运行每日分析
```bash
python main.py
```

输出示例:
```
19:00:00 | INFO     | ============================================================
19:00:00 | INFO     | Starting Daily Macro Analysis Pipeline
19:00:00 | INFO     | ============================================================
19:00:01 | INFO     | Step 1: Collecting market data...
19:00:15 | INFO     | ✓ Data collection complete: 28 assets
19:00:15 | INFO     | Step 2: Running macro analysis...
19:00:16 | INFO     | ✓ Analysis complete. Regime: neutral
19:00:16 | INFO     | Step 3: Generating investment recommendations...
19:00:16 | INFO     | Step 4: Generating reports...
19:00:17 | INFO     | ✓ HTML report: ./reports/macro_daily_20260401.html
19:00:17 | INFO     | ✓ Markdown report: ./reports/macro_daily_20260401.md
19:00:17 | INFO     | ============================================================
19:00:17 | INFO     | ✓ Daily analysis complete in 16.52s
```

### 定时任务 (可选)

使用 cron 每日盘后自动运行:

```bash
# 编辑 crontab
crontab -e

# 添加每日 19:00 (美东时间) 运行任务
0 19 * * * cd /path/to/macro-eco && /path/to/venv/bin/python main.py >> logs/cron.log 2>&1
```

## 📊 输出报告

### 报告内容
1. **执行摘要**: 市场体制、流动性指数、风险情绪、美元趋势
2. **市场概览**: 各资产类别价格和变化
3. **流动性分析**: 构成指标和解读
4. **风险情绪分析**: 构成指标和市场体制判断
5. **投资建议**: 资产配置权重和具体建议
6. **风险提示**: 主要风险点

### 报告示例

#### 市场体制判断
```
市场体制：Risk On / Risk Off / Neutral
流动性指数：65/100 (中性偏松)
风险情绪：72/100 (风险偏好)
美元趋势：走弱
资本流向：流向新兴市场
```

#### 资产配置建议
```
Risk On 环境:
- 股票：50% (超配) - 新兴市场、周期股
- 债券：20% (低配) - 缩短久期
- 商品：20% (超配) - 工业金属、原油
- 现金：10% (低配)

Risk Off 环境:
- 股票：25% (低配) - 防御板块
- 债券：45% (超配) - 长久期美债
- 商品：10% (标配) - 黄金
- 现金：20% (超配)
```

## 🏗️ 系统架构

```
macro-eco/
├── config/              # 配置文件
│   ├── settings.py     # 系统配置
│   └── ...
├── src/
│   ├── data_collector/ # 数据采集
│   │   ├── base.py
│   │   ├── yahoo.py
│   │   ├── fred.py
│   │   ├── crypto.py
│   │   ├── coordinator.py
│   │   └── database.py
│   ├── analysis_engine/ # 分析引擎
│   │   └── analyzer.py
│   └── report_generator/ # 报告生成
│       └── generator.py
├── main.py             # 主程序入口
├── requirements.txt    # Python 依赖
└── README.md          # 说明文档
```

## 📈 分析方法论

### 流动性指数 (0-100)
- **>70**: 流动性宽松 → 利好风险资产
- **50-70**: 中性
- **<50**: 流动性紧张 → 防御为主

构成:
- 美联储资产负债表 (25%)
- MOVE 指数 (20%)
- SOFR 利差 (15%)
- 信用利差 (20%)
- 跨货币基差 (10%)
- 全球 M2 增长 (10%)

### 风险情绪指数 (0-100)
- **>70**: Risk-On → 股票↑ 商品↑ 高收益债↑
- **40-70**: 中性 → 均衡配置
- **<40**: Risk-Off → 债券↑ 黄金↑ 美元↑

构成:
- VIX 指数 (20%)
- 高收益债利差 (20%)
- 美元/日元 (15%)
- 铜金比 (15%)
- 比特币 30 日动量 (15%)
- 新兴市场资金流 (15%)

## ⚙️ 配置选项

在 `.env` 文件中配置:

```bash
# 分析参数
LIQUIDITY_LOOKBACK_DAYS=252
RISK_SENTIMENT_LOOKBACK_DAYS=252
TREND_DETECTION_WINDOW_DAYS=60

# 报告参数
REPORT_TIMEZONE=America/New_York
REPORT_HOUR=19

# 通知 (可选)
EMAIL_ENABLED=False
SLACK_WEBHOOK_URL=
```

## 🧪 测试

```bash
# 运行测试
pytest tests/

# 带覆盖率
pytest tests/ --cov=src --cov-report=html
```

## 📝 日志

日志文件位于 `./logs/macro_analysis.log`

查看最新日志:
```bash
tail -f logs/macro_analysis.log
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request!

## 📄 许可证

MIT License

## ⚠️ 免责声明

本系统生成的报告仅供参考，不构成投资建议。市场有风险，投资需谨慎。

## 📧 联系方式

如有问题或建议，请提交 Issue。
