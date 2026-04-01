"""
Real-time macro analysis with full market data including equities
使用 FRED + yfinance 获取完整市场数据
"""
from fredapi import Fred
from config.settings import settings
from src.analysis_engine.analyzer import MacroAnalyzer
from src.report_generator.generator import ReportGenerator
import pandas as pd
import numpy as np
from datetime import datetime
import yfinance as yf
import asyncio
import os

# 设置代理
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:7890'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:7890'

print("=" * 70)
print("全球宏观经济与资本市场分析 - 完整数据版")
print("Global Macro & Capital Market Analysis - Full Data")
print("=" * 70)
print()

# 初始化 FRED
fred = Fred(api_key=settings.FRED_API_KEY)

# 收集真实数据
print("📊 收集真实经济数据...")
data_dict = {}

try:
    # === FRED 数据 ===
    print("\n1️⃣ 从 FRED 获取经济数据...")
    
    # 国债收益率
    data_dict['DGS2'] = fred.get_series('DGS2')
    data_dict['DGS10'] = fred.get_series('DGS10')
    data_dict['DGS30'] = fred.get_series('DGS30')
    
    # VIX 指数
    data_dict['VIX'] = fred.get_series('VIXCLS')
    
    # 原油价格
    data_dict['WTI'] = fred.get_series('DCOILWTICO')
    
    # 美联储资产负债表
    data_dict['FED_BALANCE'] = fred.get_series('WALCL') / 1e9  # 转换为十亿
    
    # 信用利差
    data_dict['HY_OAS'] = fred.get_series('BAMLH0A0HYM2')
    data_dict['IG_OAS'] = fred.get_series('BAMLCC0A0CMTRIV')
    
    print("   ✅ 国债收益率、VIX、原油、信用利差获取成功")
    
    # === Yahoo Finance 数据 (通过代理) ===
    print("\n2️⃣ 从 Yahoo Finance 获取市场数据...")
    
    # 定义要获取的标的
    tickers = {
        'SPY': '标普 500 ETF',
        'QQQ': '纳斯达克 100 ETF',
        'IWM': '罗素 2000ETF',
        'GLD': '黄金 ETF',
        'SLV': '白银 ETF',
        'USO': '原油 ETF',
        'TLT': '20 年期 + 国债 ETF',
        'HYG': '高收益债 ETF',
        'LQD': '投资级债 ETF',
        'UUP': '美元指数 ETF',
        'FXE': '欧元 ETF',
        'FXY': '日元 ETF',
        'EEM': '新兴市场 ETF',
        'VWO': '新兴市场 ETF (Vanguard)',
        'BTC-USD': '比特币',
        'ETH-USD': '以太坊'
    }
    
    market_data = {}
    
    for symbol, name in tickers.items():
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period='1mo')
            
            if not hist.empty:
                latest_close = hist['Close'].iloc[-1]
                latest_volume = hist['Volume'].iloc[-1]
                
                # 计算日变化
                if len(hist) > 1:
                    prev_close = hist['Close'].iloc[-2]
                    daily_change = ((latest_close - prev_close) / prev_close) * 100
                else:
                    daily_change = 0
                
                market_data[symbol] = {
                    'price': latest_close,
                    'volume': latest_volume,
                    'daily_change_pct': daily_change,
                    'name': name
                }
                print(f"   ✅ {symbol} ({name}): ${latest_close:.2f} ({daily_change:+.2f}%)")
            else:
                print(f"   ⚠️  {symbol} ({name}): 无数据")
                
        except Exception as e:
            print(f"   ❌ {symbol} ({name}): {str(e)[:40]}")
    
    print()
    
    # 显示最新数据
    print("=" * 70)
    print("📈 最新经济指标")
    print("=" * 70)
    
    indicators = [
        ('DGS10', '10Y 美债收益率', '%'),
        ('DGS2', '2Y 美债收益率', '%'),
        ('DGS30', '30Y 美债收益率', '%'),
        ('VIX', 'VIX 指数', ''),
        ('WTI', 'WTI 原油', '$'),
        ('FED_BALANCE', '美联储资产负债表', '$B'),
        ('HY_OAS', '高收益债利差', 'bps'),
    ]
    
    for series_id, name, unit in indicators:
        if series_id in data_dict and not data_dict[series_id].empty:
            value = data_dict[series_id].iloc[-1]
            print(f"{name:20s}: {value:8.2f} {unit}")
    
    print()
    
    # 计算收益率曲线利差
    if 'DGS10' in data_dict and 'DGS2' in data_dict:
        spread_10y_2y = data_dict['DGS10'].iloc[-1] - data_dict['DGS2'].iloc[-1]
        print(f"10Y-2Y 利差：{spread_10y_2y:.2f}%")
        
        if spread_10y_2y < 0:
            print("  ⚠️  收益率曲线倒挂 - 经济衰退预警信号")
        else:
            print("  ✅ 收益率曲线正常")
    
    print()
    
    # 显示股市数据
    print("=" * 70)
    print("📊 股市表现")
    print("=" * 70)
    
    equity_etfs = ['SPY', 'QQQ', 'IWM', 'EEM', 'VWO']
    for symbol in equity_etfs:
        if symbol in market_data:
            data = market_data[symbol]
            print(f"{symbol:6s} ({data['name']:20s}): ${data['price']:7.2f}  ({data['daily_change_pct']:+6.2f}%)")
    
    print()
    
    # 显示其他资产
    print("=" * 70)
    print("💰 其他资产类别")
    print("=" * 70)
    
    # 贵金属
    print("\n贵金属:")
    for symbol in ['GLD', 'SLV']:
        if symbol in market_data:
            data = market_data[symbol]
            print(f"  {symbol}: ${data['price']:7.2f}  ({data['daily_change_pct']:+6.2f}%)")
    
    # 债券
    print("\n债券 ETF:")
    for symbol in ['TLT', 'HYG', 'LQD']:
        if symbol in market_data:
            data = market_data[symbol]
            print(f"  {symbol}: ${data['price']:7.2f}  ({data['daily_change_pct']:+6.2f}%)")
    
    # 外汇
    print("\n外汇:")
    for symbol in ['UUP', 'FXE', 'FXY']:
        if symbol in market_data:
            data = market_data[symbol]
            print(f"  {symbol}: ${data['price']:7.2f}  ({data['daily_change_pct']:+6.2f}%)")
    
    # 加密货币
    print("\n加密货币:")
    for symbol in ['BTC-USD', 'ETH-USD']:
        if symbol in market_data:
            data = market_data[symbol]
            print(f"  {symbol}: ${data['price']:7.2f}  ({data['daily_change_pct']:+6.2f}%)")
    
    print()
    
    # 运行宏观分析
    print("=" * 70)
    print("🔍 运行宏观分析...")
    print("=" * 70)
    print()
    
    # 从真实数据构建分析输入
    latest_vix = data_dict['VIX'].iloc[-1] if not data_dict['VIX'].empty else 20
    latest_hy_spread = data_dict['HY_OAS'].iloc[-1] if not data_dict['HY_OAS'].empty else 400
    latest_ig_spread = data_dict['IG_OAS'].iloc[-1] if not data_dict['IG_OAS'].empty else 100
    fed_balance = data_dict['FED_BALANCE'].iloc[-1] if not data_dict['FED_BALANCE'].empty else 8000
    
    # 计算股市动量
    spy_return_30d = 0
    if 'SPY' in market_data and 'SPY' in data_dict:
        try:
            spy_ticker = yf.Ticker('SPY')
            spy_hist = spy_ticker.history(period='1mo')
            if len(spy_hist) > 1:
                spy_return_30d = ((spy_hist['Close'].iloc[-1] - spy_hist['Close'].iloc[0]) / spy_hist['Close'].iloc[0]) * 100
        except:
            pass
    
    # 创建分析器
    analyzer = MacroAnalyzer()
    
    # 使用真实数据生成分析
    analysis = analyzer.generate_daily_analysis(
        market_data={},
        economic_data=pd.DataFrame(),
        derived_metrics={
            'vix': latest_vix,
            'hy_spread': latest_hy_spread,
            'ig_spread': latest_ig_spread,
            'fed_balance': fed_balance,
            'spy_return_30d': spy_return_30d
        }
    )
    
    print("✅ 分析完成")
    print()
    
    # 显示分析结果
    print("=" * 70)
    print("分析结果 Analysis Results")
    print("=" * 70)
    print()
    
    print(f"市场体制 Market Regime:       {analysis['market_regime'].upper()}")
    print(f"流动性指数 Liquidity Score:   {analysis['liquidity_score']}/100")
    print(f"风险情绪 Risk Sentiment:      {analysis['risk_sentiment']}/100")
    print(f"美元趋势 Dollar Trend:        {analysis['dollar_trend']}")
    print(f"置信度 Confidence Level:      {analysis['confidence_level']}%")
    print()
    
    print("关键驱动因素 Key Drivers:")
    for i, driver in enumerate(analysis['key_drivers'], 1):
        print(f"  {i}. {driver}")
    print()
    
    # 生成投资建议
    from main import generate_recommendations
    recommendations = generate_recommendations(analysis)
    
    print("💡 投资建议 Investment Recommendations")
    print("-" * 70)
    print(f"{'资产类别':<15} {'建议':<10} {'权重':<10} {'逻辑'}")
    print("-" * 70)
    for rec in recommendations:
        rationale_short = rec['rationale'][:35] + "..." if len(rec['rationale']) > 35 else rec['rationale']
        print(f"{rec['asset_class']:<15} {rec['action']:<10} {rec['weight']}%{'':<8} {rationale_short}")
    print()
    
    # 生成报告
    print("📄 生成报告...")
    report_gen = ReportGenerator(output_dir='./reports')
    
    # 创建市场数据 DataFrame 用于报告
    report_market_data = {}
    
    # 添加股市数据
    if 'SPY' in market_data:
        report_market_data['SPY'] = pd.DataFrame({
            'close': [market_data['SPY']['price']],
            'date': [datetime.now()]
        })
    
    # 添加债市数据
    if 'DGS10' in data_dict:
        report_market_data['DGS10'] = pd.DataFrame({
            'close': [data_dict['DGS10'].iloc[-1]],
            'date': [datetime.now()]
        })
    
    # 添加 VIX
    if 'VIX' in data_dict:
        report_market_data['VIX'] = pd.DataFrame({
            'close': [data_dict['VIX'].iloc[-1]],
            'date': [datetime.now()]
        })
    
    # 添加黄金
    if 'GLD' in market_data:
        report_market_data['GLD'] = pd.DataFrame({
            'close': [market_data['GLD']['price']],
            'date': [datetime.now()]
        })
    
    # 添加原油
    if 'WTI' in data_dict:
        report_market_data['WTI'] = pd.DataFrame({
            'close': [data_dict['WTI'].iloc[-1]],
            'date': [datetime.now()]
        })
    
    md_path = report_gen.generate_markdown_report(
        analysis=analysis,
        market_data=report_market_data,
        recommendations=recommendations
    )
    
    print(f"✅ 报告已保存：{md_path}")
    print()
    
    # 显示报告预览
    print("=" * 70)
    print("📋 报告预览")
    print("=" * 70)
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
        # 显示前 50 行
        lines = content.split('\n')[:50]
        print('\n'.join(lines))
        print("\n...(更多内容请查看完整报告)")
    
    print()
    print("=" * 70)
    print("✅ 完整分析完成！")
    print("=" * 70)
    
except Exception as e:
    print(f"❌ 分析失败：{e}")
    import traceback
    traceback.print_exc()
