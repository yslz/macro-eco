#!/usr/bin/env python
"""
ETF 预测主脚本
每日运行，生成预测结果
"""
import sys
sys.path.insert(0, '.')

import pandas as pd
import numpy as np
from datetime import datetime
from loguru import logger

from config.settings import settings
from config.etf_config import ALL_ETFs, STANDARD_ETFs, PREDICTION_CONFIG
from src.etf_predictor.data.etf_data_loader import ETFDataLoader
from src.etf_predictor.data.feature_engineer import FeatureEngineer
from src.etf_predictor.models.xgboost_model import XGBoostPredictor
from src.etf_predictor.probability.probability_calibration import ProbabilityCalibrator
from src.etf_predictor.opencode.client import OpenCodeClient


def main():
    """运行 ETF 预测"""
    logger.info("="*60)
    logger.info("ETF 预测系统 - Phase 2")
    logger.info("="*60)
    
    # 1. 加载数据
    logger.info("\n步骤 1: 加载 ETF 数据...")
    loader = ETFDataLoader(api_key=settings.ALPHAVANTAGE_API_KEY)
    
    # 测试加载 3 个 ETF
    test_etfs = ['SPY', 'XLK', 'XLF']
    etf_data = {}
    
    for symbol in test_etfs:
        logger.info(f"加载 {symbol}...")
        df = loader.load_etf_data(symbol, years=5)
        
        if df is not None and not df.empty:
            etf_data[symbol] = df
            logger.info(f"  ✓ {symbol}: {len(df)} 条记录，最新价格 ${df.iloc[-1]['close']:.2f}")
        else:
            logger.warning(f"  ✗ {symbol}: 数据加载失败")
    
    if not etf_data:
        logger.error("没有成功加载任何 ETF 数据")
        return
    
    # 2. 特征工程
    logger.info("\n步骤 2: 特征工程...")
    feature_engineer = FeatureEngineer()
    
    # 为每个 ETF 创建特征
    all_features = {}
    all_targets_30d = {}
    all_targets_90d = {}
    
    for symbol, df in etf_data.items():
        logger.info(f"为 {symbol} 创建特征...")
        
        # 创建特征
        features = feature_engineer.create_all_features(df)
        
        # 创建目标变量
        target_30d = feature_engineer.create_target(df, horizon=30)
        target_90d = feature_engineer.create_target(df, horizon=90)
        
        # 对齐索引
        common_index = features.index.intersection(target_30d.index).intersection(target_90d.index)
        
        all_features[symbol] = features.loc[common_index]
        all_targets_30d[symbol] = target_30d.loc[common_index]
        all_targets_90d[symbol] = target_90d.loc[common_index]
        
        logger.info(f"  ✓ {symbol}: {features.shape[1]} 个特征，{len(common_index)} 个样本")
    
    # 合并所有数据
    combined_features = pd.concat(all_features.values(), axis=0)
    combined_target_30d = pd.concat(all_targets_30d.values(), axis=0)
    combined_target_90d = pd.concat(all_targets_90d.values(), axis=0)
    
    logger.info(f"\n合并后数据：{combined_features.shape[0]} 样本，{combined_features.shape[1]} 特征")
    
    # 3. 训练模型
    logger.info("\n步骤 3: 训练 XGBoost 模型...")
    model = XGBoostPredictor(params={
        'n_estimators': 100,
        'max_depth': 6,
        'learning_rate': 0.1,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'random_state': 42,
        'n_jobs': -1
    })
    
    training_result = model.train(
        combined_features,
        combined_target_30d,
        combined_target_90d
    )
    
    logger.info(f"训练完成 - 30 天 R²: {training_result['train_score_30d']:.4f}, "
                f"90 天 R²: {training_result['train_score_90d']:.4f}")
    
    # 4. 生成预测
    logger.info("\n步骤 4: 生成预测...")
    
    # 使用最新数据预测
    latest_features = combined_features.iloc[-len(etf_data):]  # 每个 ETF 最新一行
    
    predictions = model.predict(latest_features)
    probabilities = model.predict_probability(latest_features)
    
    logger.info("\n预测结果:")
    for symbol in etf_data.keys():
        logger.info(f"\n{symbol}:")
        logger.info(f"  30 天：上涨概率 {probabilities['prob_up_30d']:.1f}%, "
                    f"期望回报 {probabilities['expected_return_30d']:.2f}%")
        logger.info(f"  90 天：上涨概率 {probabilities['prob_up_90d']:.1f}%, "
                    f"期望回报 {probabilities['expected_return_90d']:.2f}%")
    
    # 5. OPENCODE 解读
    logger.info("\n步骤 5: OPENCODE 解读预测...")
    client = OpenCodeClient(timeout=90)
    
    # 准备解读数据
    interpretation_data = {
        'XLK': {
            'prob_up_30d': probabilities['prob_up_30d'],
            'prob_down_30d': probabilities['prob_down_30d'],
            'expected_return_30d': probabilities['expected_return_30d'],
            'prob_up_90d': probabilities['prob_up_90d'],
            'prob_down_90d': probabilities['prob_down_90d'],
            'expected_return_90d': probabilities['expected_return_90d']
        }
    }
    
    market_context = {
        'treasury_10y': 4.35,
        'vix': 30.61,
        'spy_price': 650.34
    }
    
    # 生成解读
    interpretation = client.interpret_prediction(
        symbol='XLK',
        prediction_data=interpretation_data['XLK'],
        market_context=market_context
    )
    
    logger.info("\nOPENCODE 解读:")
    logger.info(interpretation)
    
    logger.info("\n" + "="*60)
    logger.info("✅ Phase 2 预测完成!")
    logger.info("="*60)
    
    return {
        'predictions': predictions,
        'probabilities': probabilities,
        'interpretation': interpretation
    }


if __name__ == '__main__':
    result = main()
