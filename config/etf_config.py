"""
行业 ETF 配置
"""

# 11 个标准行业 ETF
STANDARD_ETFs = {
    'XLK': 'Technology',  # 科技
    'XLF': 'Financial',  # 金融
    'XLV': 'Health Care',  # 医疗
    'XLY': 'Consumer Discretionary',  # 非必需消费
    'XLP': 'Consumer Staples',  # 必需消费
    'XLE': 'Energy',  # 能源
    'XLI': 'Industrial',  # 工业
    'XLB': 'Materials',  # 材料
    'XLRE': 'Real Estate',  # 房地产
    'XLU': 'Utilities',  # 公用事业
    'XLC': 'Communication Services',  # 通讯服务
}

# 热门主题 ETF (约 15 个)
THEME_ETFs = {
    'SOXX': 'Semiconductors',  # 半导体
    'IBB': 'Biotechnology',  # 生物科技
    'ARKK': 'Innovation',  # 创新
    'KWEB': 'China Internet',  # 中国互联网
    'SMH': 'Semiconductor',  # 半导体
    'XBI': 'Biotech',  # 生物科技
    'XRT': 'Retail',  # 零售
    'GDXJ': 'Gold Miners Junior',  # 小型金矿
    'XHB': 'Homebuilders',  # 房屋建筑
    'KRE': 'Regional Banks',  # 地区银行
    'XOP': 'Oil & Gas',  # 石油天然气
    'ITB': 'Home Construction',  # 房屋建造
    'HBI': 'Banks',  # 银行
    'TAN': 'Solar',  # 太阳能
    'LIT': 'Lithium',  # 锂
}

# 所有 ETF
ALL_ETFs = {**STANDARD_ETFs, **THEME_ETFs}

# 基准 ETF
BENCHMARK_ETF = 'SPY'  # 标普 500

# 预测配置
PREDICTION_CONFIG = {
    'horizon_short': 30,  # 短期预测：30 天
    'horizon_medium': 90,  # 中期预测：90 天
    'backtest_years': 10,  # 回测年数：10 年
}
