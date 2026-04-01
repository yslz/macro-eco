#!/usr/bin/env python
"""
Phase 2 简化测试
不依赖 XGBoost，只测试数据加载和 OPENCODE
"""
import sys
sys.path.insert(0, '.')

import pandas as pd
from datetime import datetime
from loguru import logger

from config.settings import settings
from config.etf_config import STANDARD_ETFs
from src.etf_predictor.data.etf_data_loader import ETFDataLoader
from src.etf_predictor.data.feature_engineer import FeatureEngineer
from src.etf_predictor.opencode.client import OpenCodeClient


def main():
    """Phase 2 简化测试"""
    logger.info("="*60)
    logger.info("Phase 2 简化测试 - 数据加载 + OPENCODE")
    logger.info("="*60)
    
    # 1. 加载数据
    logger.info("\n步骤 1: 加载 ETF 数据...")
    loader = ETFDataLoader(api_key=settings.ALPHAVANTAGE_API_KEY)
    
    # 测试加载 SPY
    logger.info("加载 SPY (过去 2 年数据)...")
    spy_df = loader.load_etf_data('SPY', years=2)
    
    if spy_df is None or spy_df.empty:
        logger.error("SPY 数据加载失败")
        return
    
    logger.info(f"✓ SPY 加载成功：{len(spy_df)} 条记录")
    logger.info(f"  日期范围：{spy_df.iloc[0]['date']} 至 {spy_df.iloc[-1]['date']}")
    logger.info(f"  最新价格：${spy_df.iloc[-1]['close']:.2f}")
    
    # 2. 特征工程
    logger.info("\n步骤 2: 特征工程...")
    feature_engineer = FeatureEngineer()
    
    features = feature_engineer.create_all_features(spy_df)
    
    logger.info(f"✓ 特征创建完成：{features.shape[1]} 个特征")
    logger.info(f"  特征列表：{list(features.columns)[:8]}...")
    
    # 显示最新特征值
    logger.info(f"\n  最新特征值:")
    latest = features.iloc[-1]
    for col in ['return_1d', 'return_5d', 'return_20d', 'volatility_20d', 'rsi_14']:
        if col in latest:
            logger.info(f"    {col}: {latest[col]:.4f}")
    
    # 3. OPENCODE 解读
    logger.info("\n步骤 3: OPENCODE 解读市场数据...")
    client = OpenCodeClient(timeout=90)
    
    prompt = f"""基于以下 SPY (标普 500 ETF) 数据，请给出简短的市场分析:

【当前数据】
最新价格：${spy_df.iloc[-1]['close']:.2f}
5 日收益率：{latest.get('return_5d', 0)*100:.2f}%
20 日收益率：{latest.get('return_20d', 0)*100:.2f}%
20 日波动率：{latest.get('volatility_20d', 0)*100:.2f}%
RSI(14): {latest.get('rsi_14', 50):.1f}

请用 150 字解读当前市场状态和短期展望。"""

    logger.info("调用 OPENCODE...")
    interpretation = client.chat(prompt)
    
    logger.info("\nOPENCODE 分析:")
    logger.info(interpretation)
    
    logger.info("\n" + "="*60)
    logger.info("✅ Phase 2 简化测试完成!")
    logger.info("="*60)
    
    return {
        'data_loaded': len(spy_df),
        'features_created': features.shape[1],
        'interpretation': interpretation
    }


if __name__ == '__main__':
    result = main()
