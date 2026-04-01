#!/usr/bin/env python
"""
美股行业 ETF 预测流程
预测 11 个标准行业 ETF
"""
import sys
sys.path.insert(0, '.')

import pandas as pd
from datetime import datetime
from loguru import logger

from config.etf_config import PREDICTION_CONFIG, US_SECTOR_ETF_LIST
from src.etf_predictor.data.akshare_loader import AKShareETFLoader
from src.etf_predictor.data.feature_engineer import FeatureEngineer
from src.etf_predictor.models.xgboost_model import XGBoostPredictor
from src.etf_predictor.opencode.client import OpenCodeClient


def main():
    """运行美股行业 ETF 预测"""
    logger.info("="*60)
    logger.info("美股行业 ETF 预测 - 11 个行业 - Phase 3")
    logger.info("="*60)
    
    # 1. 加载数据
    logger.info("\n【步骤 1】加载美股行业 ETF 数据...")
    loader = AKShareETFLoader()
    
    # 使用 11 个行业 ETF
    sector_etfs = list(US_SECTOR_ETF_LIST.keys())
    
    etf_data = {}
    
    for symbol in sector_etfs:
        logger.info(f"加载 {symbol} ({US_SECTOR_ETF_LIST.get(symbol, 'Unknown')})...")
        df = loader.load_us_etf_data(symbol, years=2)
        
        if df is not None and not df.empty:
            etf_data[symbol] = df
            logger.info(f"  ✓ {symbol}: {len(df)} 条记录，最新 ${df.iloc[-1]['close']:.2f}")
        else:
            logger.warning(f"  ✗ {symbol}: 加载失败")
    
    if not etf_data:
        logger.error("没有成功加载任何 ETF 数据")
        return
    
    logger.info(f"\n共加载 {len(etf_data)} 个行业 ETF")
    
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
    
    # 4. 生成预测
    logger.info("\n【步骤 4】生成行业 ETF 预测...")
    
    # 使用最新数据预测
    latest_features = combined_features.iloc[-len(etf_data):]
    probabilities = model.predict_probability(latest_features)
    
    logger.info("\n模型预测结果:")
    logger.info("-" * 60)
    logger.info(f"{'代码':<8} {'行业':<15} {'价格':<10} {'30 天':<15} {'90 天':<15}")
    logger.info("-" * 60)
    
    for i, symbol in enumerate(etf_data.keys()):
        name = US_SECTOR_ETF_LIST.get(symbol, symbol)
        current_price = etf_data[symbol].iloc[-1]['close']
        
        # 计算该 ETF 的单独预测
        symbol_idx = list(etf_data.keys()).index(symbol)
        single_feature = latest_features.iloc[symbol_idx:symbol_idx+1]
        single_pred = model.predict(single_feature)
        
        prob_up_30 = (single_pred['return_30d'][0] > 0) * 100
        exp_return_30 = single_pred['return_30d'][0] * 100
        prob_up_90 = (single_pred['return_90d'][0] > 0) * 100
        exp_return_90 = single_pred['return_90d'][0] * 100
        
        logger.info(f"{symbol:<8} {name:<15} ${current_price:<9.2f} {prob_up_30:>5.1f}% {exp_return_30:>+7.2f}%  {prob_up_90:>5.1f}% {exp_return_90:>+7.2f}%")
    
    logger.info("-" * 60)
    
    # 5. OPENCODE 解读
    logger.info("\n【步骤 5】OPENCODE 解读...")
    client = OpenCodeClient(timeout=120)
    
    # 解读几个代表性行业
    interpretation_symbols = ['XLK', 'XLF', 'XLV']
    
    for symbol in interpretation_symbols:
        name = US_SECTOR_ETF_LIST.get(symbol, symbol)
        current_price = etf_data[symbol].iloc[-1]['close']
        
        # 获取该 ETF 的预测
        symbol_idx = list(etf_data.keys()).index(symbol)
        single_feature = latest_features.iloc[symbol_idx:symbol_idx+1]
        single_pred = model.predict(single_feature)
        
        pred_data = {
            'prob_up_30d': float((single_pred['return_30d'][0] > 0) * 100),
            'prob_down_30d': float((single_pred['return_30d'][0] <= 0) * 100),
            'expected_return_30d': float(single_pred['return_30d'][0] * 100),
            'prob_up_90d': float((single_pred['return_90d'][0] > 0) * 100),
            'prob_down_90d': float((single_pred['return_90d'][0] <= 0) * 100),
            'expected_return_90d': float(single_pred['return_90d'][0] * 100)
        }
        
        market_context = {
            'current_price': float(current_price),
            'name': name,
            'market': '美股行业'
        }
        
        logger.info(f"\n请求 OPENCODE 解读 {symbol} ({name})...")
        interpretation = client.interpret_prediction(
            symbol=f"{symbol} ({name})",
            prediction_data=pred_data,
            market_context=market_context
        )
        
        logger.info(f"\n【{symbol} OPENCODE 解读】")
        logger.info(interpretation)
    
    logger.info("\n" + "="*60)
    logger.info("✅ 美股行业 ETF 预测完成!")
    logger.info("="*60)
    
    return {
        'etf_data': etf_data,
        'features': combined_features.shape[1],
        'probabilities': probabilities
    }


if __name__ == '__main__':
    result = main()
