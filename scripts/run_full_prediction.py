#!/usr/bin/env python
"""
完整 ETF 预测流程
使用 AKShare 数据源
"""
import sys
sys.path.insert(0, '.')

import pandas as pd
import numpy as np
from datetime import datetime
from loguru import logger

from config.etf_config import PREDICTION_CONFIG
from src.etf_predictor.data.akshare_loader import AKShareETFLoader, A_ETF_LIST
from src.etf_predictor.data.feature_engineer import FeatureEngineer
from src.etf_predictor.models.xgboost_model import XGBoostPredictor
from src.etf_predictor.opencode.client import OpenCodeClient


def main():
    """运行完整预测流程"""
    logger.info("="*60)
    logger.info("ETF 完整预测流程 - Phase 3")
    logger.info("="*60)
    
    # 1. 加载数据
    logger.info("\n【步骤 1】加载 ETF 数据...")
    loader = AKShareETFLoader()
    
    # 测试 3 个 A 股 ETF
    test_etfs = ['510300', '510500', '518880']  # 沪深 300、中证 500、黄金
    
    etf_data = {}
    for symbol in test_etfs:
        logger.info(f"加载 {symbol} ({A_ETF_LIST.get(symbol, 'Unknown')})...")
        df = loader.load_a_etf_data(symbol, years=3)
        
        if df is not None and not df.empty:
            etf_data[symbol] = df
            logger.info(f"  ✓ {symbol}: {len(df)} 条记录，最新 ¥{df.iloc[-1]['close']:.2f}")
        else:
            logger.warning(f"  ✗ {symbol}: 加载失败")
    
    if not etf_data:
        logger.error("没有成功加载任何 ETF 数据")
        return
    
    # 2. 特征工程
    logger.info("\n【步骤 2】特征工程...")
    feature_engineer = FeatureEngineer()
    
    all_features = {}
    all_targets_30d = {}
    all_targets_90d = {}
    
    for symbol, df in etf_data.items():
        logger.info(f"为 {symbol} 创建特征...")
        
        # 创建特征
        features = feature_engineer.create_all_features(df)
        
        # 创建目标
        target_30d = feature_engineer.create_target(df, horizon=30)
        target_90d = feature_engineer.create_target(df, horizon=90)
        
        # 对齐
        common_index = features.index.intersection(target_30d.index).intersection(target_90d.index)
        
        all_features[symbol] = features.loc[common_index]
        all_targets_30d[symbol] = target_30d.loc[common_index]
        all_targets_90d[symbol] = target_90d.loc[common_index]
        
        logger.info(f"  ✓ {symbol}: {features.shape[1]} 特征，{len(common_index)} 样本")
    
    # 合并数据
    combined_features = pd.concat(all_features.values(), axis=0)
    combined_target_30d = pd.concat(all_targets_30d.values(), axis=0)
    combined_target_90d = pd.concat(all_targets_90d.values(), axis=0)
    
    logger.info(f"\n合并数据：{combined_features.shape[0]} 样本，{combined_features.shape[1]} 特征")
    
    # 3. 训练模型
    logger.info("\n【步骤 3】训练 XGBoost 模型...")
    
    try:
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
        
        logger.info(f"✓ 训练完成 - 30 天 R²: {training_result['train_score_30d']:.4f}, "
                    f"90 天 R²: {training_result['train_score_90d']:.4f}")
        
    except Exception as e:
        logger.error(f"模型训练失败：{e}")
        logger.info("继续生成简单预测...")
        model = None
    
    # 4. 生成预测
    logger.info("\n【步骤 4】生成预测...")
    
    if model is not None:
        # 使用最新数据预测
        latest_features = combined_features.iloc[-len(etf_data):]
        probabilities = model.predict_probability(latest_features)
        
        logger.info("\n模型预测结果:")
        for i, symbol in enumerate(etf_data.keys()):
            logger.info(f"\n{symbol} ({A_ETF_LIST.get(symbol, '')}):")
            logger.info(f"  30 天：上涨 {probabilities['prob_up_30d']:.1f}%, "
                        f"期望回报 {probabilities['expected_return_30d']:.2f}%")
            logger.info(f"  90 天：上涨 {probabilities['prob_up_90d']:.1f}%, "
                        f"期望回报 {probabilities['expected_return_90d']:.2f}%")
    else:
        # 简单趋势预测
        probabilities = {}
        for symbol, df in etf_data.items():
            returns_30d = df['close'].pct_change(30).iloc[-1]
            returns_90d = df['close'].pct_change(90).iloc[-1]
            
            probabilities[symbol] = {
                'prob_up_30d': 50 if returns_30d > 0 else 50,
                'expected_return_30d': returns_30d * 100,
                'prob_up_90d': 50 if returns_90d > 0 else 50,
                'expected_return_90d': returns_90d * 100
            }
            
            logger.info(f"\n{symbol}:")
            logger.info(f"  30 日收益：{returns_30d*100:.2f}%")
            logger.info(f"  90 日收益：{returns_90d*100:.2f}%")
    
    # 5. OPENCODE 解读
    logger.info("\n【步骤 5】OPENCODE 解读...")
    client = OpenCodeClient(timeout=90)
    
    # 准备解读数据
    for symbol in list(etf_data.keys())[:1]:  # 只解读第一个
        name = A_ETF_LIST.get(symbol, symbol)
        current_price = etf_data[symbol].iloc[-1]['close']
        
        if model is not None:
            pred_data = {
                'prob_up_30d': probabilities['prob_up_30d'],
                'prob_down_30d': probabilities['prob_down_30d'],
                'expected_return_30d': probabilities['expected_return_30d'],
                'prob_up_90d': probabilities['prob_up_90d'],
                'prob_down_90d': probabilities['prob_down_90d'],
                'expected_return_90d': probabilities['expected_return_90d']
            }
        else:
            pred_data = probabilities[symbol]
        
        market_context = {
            'current_price': float(current_price),
            'name': name
        }
        
        logger.info(f"请求 OPENCODE 解读 {symbol}...")
        interpretation = client.interpret_prediction(
            symbol=f"{symbol} ({name})",
            prediction_data=pred_data,
            market_context=market_context
        )
        
        logger.info(f"\n【{symbol} OPENCODE 解读】")
        logger.info(interpretation)
    
    logger.info("\n" + "="*60)
    logger.info("✅ 完整预测流程完成!")
    logger.info("="*60)
    
    return {
        'etf_data': etf_data,
        'features': combined_features.shape[1],
        'probabilities': probabilities if model is not None else 'simple_trend'
    }


if __name__ == '__main__':
    result = main()
