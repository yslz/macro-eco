# .env 配置指南

## 📋 文件位置
`.env` 文件已创建在项目根目录

## ⚙️ 必要配置 (必须修改)

### 1. FRED API Key (必须)
```bash
# 获取免费 API key: https://fred.stlouisfed.org/docs/api/api_key.html
FRED_API_KEY=你的_fred_api_key
```

**获取步骤**:
1. 访问 https://fred.stlouisfed.org/docs/api/api_key.html
2. 填写申请表（免费，立即获取）
3. 复制 API key 到 `.env` 文件

### 2. 数据库连接 (如果使用 PostgreSQL)
```bash
DATABASE_URL=postgresql://用户名：密码@localhost:5432/macro_analysis
```

**快速设置 PostgreSQL**:
```bash
# 安装 PostgreSQL
sudo apt install postgresql  # Linux
brew install postgresql      # macOS

# 启动服务
sudo systemctl start postgresql  # Linux
brew services start postgresql   # macOS

# 创建数据库
createdb macro_analysis
```

**如果不想用 PostgreSQL，可以改用 SQLite**:
```bash
DATABASE_URL=sqlite:///./macro_analysis.db
```

## 🔧 可选配置

### 3. AlphaVantage API Key (可选，作为 Yahoo Finance 备用)
```bash
ALPHAVANTAGE_API_KEY=你的_api_key
```
获取地址：https://www.alphavantage.co/support/#api-key

### 4. CoinGecko API Key (可选，提高速率限制)
```bash
COINGECKO_API_KEY=你的_api_key
```
免费版不需要 API key，但有限制

### 5. 邮件通知 (可选)
```bash
EMAIL_ENABLED=True
EMAIL_USER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password  # Gmail 应用专用密码
EMAIL_RECIPIENTS=recipient@example.com
```

### 6. Slack 通知 (可选)
```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

## 🚀 快速开始

### 最小化配置 (仅修改 FRED API key)
```bash
# 1. 获取 FRED API key
# 2. 编辑 .env 文件，填入:
FRED_API_KEY=你的_key

# 3. 使用 SQLite (无需安装 PostgreSQL)
# 修改:
DATABASE_URL=sqlite:///./macro_analysis.db

# 4. 运行演示
python demo.py
```

## 📝 配置说明

### 应用配置
- `APP_ENV`: 运行环境 (development/production)
- `DEBUG`: 调试模式 (True/False)

### 数据采集配置
- `DATA_DIR`: 数据存放目录
- `CACHE_EXPIRY_SECONDS`: 缓存过期时间 (秒)
- `MAX_RETRIES`: 请求重试次数
- `REQUEST_TIMEOUT`: 请求超时时间 (秒)

### 分析配置
- `LIQUIDITY_LOOKBACK_DAYS`: 流动性分析回溯天数 (默认 252 交易日)
- `RISK_SENTIMENT_LOOKBACK_DAYS`: 风险情绪回溯天数
- `TREND_DETECTION_WINDOW_DAYS`: 趋势检测窗口天数

### 报告配置
- `REPORT_DIR`: 报告输出目录
- `REPORT_TIMEZONE`: 时区 (America/New_York 为美东时间)
- `REPORT_HOUR`: 每日报告生成时间 (24 小时制)

### 监控配置
- `LOG_LEVEL`: 日志级别 (DEBUG/INFO/WARNING/ERROR)
- `LOG_FILE`: 日志文件路径
- `METRICS_ENABLED`: 是否启用指标收集

## ⚠️ 注意事项

1. **不要将 `.env` 文件提交到 Git** - 已添加到 `.gitignore`
2. **生产环境请使用强密码**
3. **定期更新 API key**
4. **日志文件会持续增长，建议定期清理**

## 🔍 验证配置

运行以下命令验证配置：
```bash
# 测试 FRED API
python -c "from config.settings import settings; print(f'FRED API Key: {settings.FRED_API_KEY[:10]}...')"

# 测试数据库连接
python -c "from config.settings import settings; print(f'Database: {settings.DATABASE_URL}')"
```

## 📞 故障排除

### 问题：FRED API key 无效
**解决**: 
- 检查 API key 是否正确复制
- 确认没有多余空格
- 重新申请新的 API key

### 问题：数据库连接失败
**解决**:
- 检查 PostgreSQL 是否运行
- 确认数据库已创建
- 检查用户名密码是否正确

### 问题：找不到 .env 文件
**解决**:
```bash
# 确认文件存在
ls -la .env

# 如果不存在，重新创建
cp .env.example .env
```

## 📚 更多帮助

查看完整文档:
- README.md - 项目说明
- IMPLEMENTATION_SUMMARY.md - 实施总结
- docs/系统设计文档.md - 详细设计
