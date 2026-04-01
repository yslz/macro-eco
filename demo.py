"""
Demo script showing the full macro analysis system
"""
import asyncio
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

from src.analysis_engine.analyzer import (
    LiquidityAnalyzer,
    RiskSentimentAnalyzer,
    DollarFlowAnalyzer,
    MacroAnalyzer
)
from src.report_generator.generator import ReportGenerator


def generate_mock_market_data():
    """Generate realistic mock market data for demo"""
    np.random.seed(42)
    
    # Generate date range
    dates = pd.date_range(end=datetime.now(), periods=90, freq='D')
    
    market_data = {}
    
    # DXY (US Dollar Index)
    dxy_prices = 100 + np.cumsum(np.random.randn(90) * 0.3)
    market_data['DX-Y.NYB'] = pd.DataFrame({
        'date': dates,
        'close': dxy_prices,
        'open': dxy_prices + np.random.randn(90) * 0.1,
        'high': dxy_prices + np.abs(np.random.randn(90) * 0.2),
        'low': dxy_prices - np.abs(np.random.randn(90) * 0.2),
        'volume': np.random.randint(1e6, 1e7, 90)
    })
    
    # EUR/USD
    eurusd = 1.08 + np.cumsum(np.random.randn(90) * 0.005)
    market_data['EURUSD=X'] = pd.DataFrame({
        'date': dates,
        'close': eurusd,
        'open': eurusd + np.random.randn(90) * 0.002,
        'high': eurusd + np.abs(np.random.randn(90) * 0.003),
        'low': eurusd - np.abs(np.random.randn(90) * 0.003),
        'volume': np.random.randint(1e5, 1e6, 90)
    })
    
    # USD/JPY
    usdjpy = 145 + np.cumsum(np.random.randn(90) * 0.5)
    market_data['USDJPY=X'] = pd.DataFrame({
        'date': dates,
        'close': usdjpy,
        'open': usdjpy + np.random.randn(90) * 0.3,
        'high': usdjpy + np.abs(np.random.randn(90) * 0.5),
        'low': usdjpy - np.abs(np.random.randn(90) * 0.5),
        'volume': np.random.randint(1e5, 1e6, 90)
    })
    
    # Gold
    gold = 2000 + np.cumsum(np.random.randn(90) * 15)
    market_data['GC=F'] = pd.DataFrame({
        'date': dates,
        'close': gold,
        'open': gold + np.random.randn(90) * 10,
        'high': gold + np.abs(np.random.randn(90) * 20),
        'low': gold - np.abs(np.random.randn(90) * 20),
        'volume': np.random.randint(1e5, 5e5, 90)
    })
    
    # WTI Oil
    wti = 80 + np.cumsum(np.random.randn(90) * 2)
    market_data['CL=F'] = pd.DataFrame({
        'date': dates,
        'close': wti,
        'open': wti + np.random.randn(90) * 1,
        'high': wti + np.abs(np.random.randn(90) * 2),
        'low': wti - np.abs(np.random.randn(90) * 2),
        'volume': np.random.randint(1e5, 5e5, 90)
    })
    
    # VIX
    vix = 20 + np.abs(np.random.randn(90) * 5)
    market_data['^VIX'] = pd.DataFrame({
        'date': dates,
        'close': vix,
        'open': vix + np.random.randn(90) * 2,
        'high': vix + np.abs(np.random.randn(90) * 3),
        'low': vix - np.abs(np.random.randn(90) * 3),
        'volume': np.zeros(90)
    })
    
    # Bitcoin (mock)
    btc = 50000 + np.cumsum(np.random.randn(90) * 1000)
    market_data['BTC'] = pd.DataFrame({
        'date': dates,
        'close': btc,
        'open': btc + np.random.randn(90) * 500,
        'high': btc + np.abs(np.random.randn(90) * 1000),
        'low': btc - np.abs(np.random.randn(90) * 1000),
        'volume': np.random.randint(1e9, 1e10, 90)
    })
    
    # Treasury yields (mock data)
    for series in ['DGS2', 'DGS5', 'DGS10', 'DGS30']:
        base_yield = {'DGS2': 4.5, 'DGS5': 4.2, 'DGS10': 4.0, 'DGS30': 4.2}[series]
        yields = base_yield + np.cumsum(np.random.randn(90) * 0.05)
        market_data[series] = pd.DataFrame({
            'date': dates,
            'value': yields,
            'timestamp': dates
        })
    
    # Credit spreads (mock)
    market_data['BAMLH0A0HYM2'] = pd.DataFrame({
        'date': dates,
        'value': 400 + np.random.randn(90) * 30,
        'timestamp': dates
    })
    
    market_data['BAMLCC0A0CMTRIV'] = pd.DataFrame({
        'date': dates,
        'value': 100 + np.random.randn(90) * 10,
        'timestamp': dates
    })
    
    return market_data


async def run_demo():
    """Run complete demo with mock data"""
    print("=" * 70)
    print("全球宏观经济与资本流向分析系统 - 演示")
    print("Global Macro Analysis System Demo")
    print("=" * 70)
    print()
    
    # Generate mock data
    print("📊 生成模拟市场数据...")
    market_data = generate_mock_market_data()
    print(f"✓ 已生成 {len(market_data)} 个资产类别的模拟数据")
    print()
    
    # Run analysis
    print("🔍 运行宏观分析...")
    analyzer = MacroAnalyzer()
    
    analysis = analyzer.generate_daily_analysis(
        market_data=market_data,
        economic_data=pd.DataFrame(),
        derived_metrics={}
    )
    
    print(f"✓ 分析完成")
    print()
    
    # Display results
    print("=" * 70)
    print("分析结果 Analysis Results")
    print("=" * 70)
    print()
    
    print(f"市场体制 Market Regime:           {analysis['market_regime'].upper()}")
    print(f"流动性指数 Liquidity Score:       {analysis['liquidity_score']}/100")
    print(f"风险情绪 Risk Sentiment:          {analysis['risk_sentiment']}/100")
    print(f"美元趋势 Dollar Trend:            {analysis['dollar_trend']}")
    print(f"资本流向 Capital Flow:            {analysis['dollar_flow_direction']}")
    print(f"置信度 Confidence Level:          {analysis['confidence_level']}%")
    print()
    
    print("关键驱动因素 Key Drivers:")
    for i, driver in enumerate(analysis['key_drivers'], 1):
        print(f"  {i}. {driver}")
    print()
    
    # Generate recommendations
    print("💡 生成投资建议...")
    from main import generate_recommendations
    recommendations = generate_recommendations(analysis)
    
    print()
    print("资产配置建议 Asset Allocation:")
    print("-" * 70)
    print(f"{'资产类别':<15} {'建议':<15} {'权重':<10} {'逻辑'}")
    print("-" * 70)
    for rec in recommendations:
        print(f"{rec['asset_class']:<15} {rec['action']:<15} {rec['weight']}%{'':<8} {rec['rationale'][:40]}")
    print()
    
    # Generate reports
    print("📄 生成报告...")
    report_gen = ReportGenerator(output_dir='./demo_reports')
    
    md_path = report_gen.generate_markdown_report(
        analysis=analysis,
        market_data=market_data,
        recommendations=recommendations
    )
    
    html_path = report_gen.generate_html_report(
        analysis=analysis,
        market_data=market_data,
        recommendations=recommendations
    )
    
    print(f"✓ Markdown 报告：{md_path}")
    print(f"✓ HTML 报告：{html_path}")
    print()
    
    print("=" * 70)
    print("✅ 演示完成！")
    print("=" * 70)
    print()
    print("下一步 Next Steps:")
    print("1. 获取 FRED API key: https://fred.stlouisfed.org/docs/api/api_key.html")
    print("2. 复制 .env.example 到 .env 并填入 API key")
    print("3. 运行 python main.py 进行真实数据分析")
    print()


if __name__ == "__main__":
    asyncio.run(run_demo())
