#!/usr/bin/env python
"""
ETF 预测器测试脚本
测试 Phase 1 基础功能
"""
import sys
sys.path.insert(0, '..')

from config.settings import settings
from config.etf_config import STANDARD_ETFs, THEME_ETFs
from src.etf_predictor import ETFDataLoader, FeatureEngineer, XGBoostPredictor
from src.etf_predictor.opencode.client import OpenCodeClient

def test_data_loading():
    """测试数据加载"""
    print("\n" + "="*60)
    print("测试 1: ETF 数据加载")
    print("="*60)
    
    loader = ETFDataLoader(api_key=settings.ALPHAVANTAGE_API_KEY)
    
    # 测试加载 3 个 ETF
    test_etfs = ['XLK', 'XLF', 'SPY']
    
    for symbol in test_etfs:
        print(f"\n加载 {symbol}...")
        df = loader.load_etf_data(symbol, years=2)
        
        if df is not None and not df.empty:
            print(f"  ✓ 成功：{len(df)} 条记录")
            print(f"  最新价格：${df.iloc[-1]['close']:.2f}")
            print(f"  日期范围：{df.iloc[0]['date']} 至 {df.iloc[-1]['date']}")
        else:
            print(f"  ✗ 失败")
    
    print("\n数据加载测试完成")


def test_feature_engineering():
    """测试特征工程"""
    print("\n" + "="*60)
    print("测试 2: 特征工程")
    print("="*60)
    
    loader = ETFDataLoader(api_key=settings.ALPHAVANTAGE_API_KEY)
    feature_engineer = FeatureEngineer()
    
    # 加载 SPY 数据
    print("\n加载 SPY 数据...")
    spy_df = loader.load_etf_data('SPY', years=2)
    
    if spy_df is None or spy_df.empty:
        print("  ✗ 数据加载失败")
        return
    
    print(f"  ✓ 加载成功：{len(spy_df)} 条记录")
    
    # 创建特征
    print("\n创建特征...")
    features = feature_engineer.create_all_features(spy_df)
    
    print(f"  ✓ 特征创建完成")
    print(f"  特征数：{features.shape[1]}")
    print(f"  样本数：{features.shape[0]}")
    print(f"  特征列表：{list(features.columns)[:10]}...")
    
    print("\n特征工程测试完成")


def test_opencode():
    """测试 OPENCODE 调用"""
    print("\n" + "="*60)
    print("测试 3: OPENCODE 调用")
    print("="*60)
    
    client = OpenCodeClient()
    
    # 测试简单问题
    print("\n测试 OPENCODE 对话...")
    prompt = "请用 50 字以内介绍什么是 ETF 投资"
    
    print(f"问题：{prompt}")
    response = client.chat(prompt)
    
    print(f"\nOPENCODE 回答:\n{response}")
    
    print("\nOPENCODE 测试完成")


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("ETF 预测器 Phase 1 测试")
    print("="*60)
    
    # 测试 1: 数据加载
    test_data_loading()
    
    # 测试 2: 特征工程
    test_feature_engineering()
    
    # 测试 3: OPENCODE
    test_opencode()
    
    print("\n" + "="*60)
    print("所有测试完成!")
    print("="*60)


if __name__ == '__main__':
    main()
