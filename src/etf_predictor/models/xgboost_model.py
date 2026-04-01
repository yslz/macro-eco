"""
XGBoost 预测模型
用于 ETF 收益率预测
"""
import xgboost as xgb
import pandas as pd
import numpy as np
from typing import Dict, Tuple
from sklearn.model_selection import TimeSeriesSplit
from loguru import logger


class XGBoostPredictor:
    """XGBoost ETF 预测器"""
    
    def __init__(self, params: Dict = None):
        """
        初始化 XGBoost 模型
        
        Args:
            params: XGBoost 参数
        """
        self.params = params or {
            'n_estimators': 100,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42,
            'n_jobs': -1
        }
        
        self.model_30d = None
        self.model_90d = None
        self.feature_names = None
    
    def train(self, features: pd.DataFrame, 
              target_30d: pd.Series, 
              target_90d: pd.Series) -> Dict:
        """
        训练模型
        
        Args:
            features: 特征数据
            target_30d: 30 天收益率目标
            target_90d: 90 天收益率目标
            
        Returns:
            训练结果
        """
        logger.info(f"训练 XGBoost 模型，特征数：{features.shape[1]}, 样本数：{features.shape[0]}")
        
        self.feature_names = features.columns.tolist()
        
        # 时间序列交叉验证
        tscv = TimeSeriesSplit(n_splits=5)
        
        # 训练 30 天模型
        logger.info("训练 30 天预测模型...")
        self.model_30d = xgb.XGBRegressor(**self.params)
        self.model_30d.fit(features, target_30d)
        
        # 训练 90 天模型
        logger.info("训练 90 天预测模型...")
        self.model_90d = xgb.XGBRegressor(**self.params)
        self.model_90d.fit(features, target_90d)
        
        # 计算训练集表现
        train_score_30d = self.model_30d.score(features, target_30d)
        train_score_90d = self.model_90d.score(features, target_90d)
        
        logger.info(f"训练完成 - 30 天 R²: {train_score_30d:.4f}, 90 天 R²: {train_score_90d:.4f}")
        
        return {
            'train_score_30d': train_score_30d,
            'train_score_90d': train_score_90d
        }
    
    def predict(self, features: pd.DataFrame) -> Dict[str, np.ndarray]:
        """
        预测
        
        Args:
            features: 特征数据
            
        Returns:
            预测结果
        """
        if self.model_30d is None or self.model_90d is None:
            raise ValueError("模型未训练")
        
        pred_30d = self.model_30d.predict(features)
        pred_90d = self.model_90d.predict(features)
        
        return {
            'return_30d': pred_30d,
            'return_90d': pred_90d
        }
    
    def predict_probability(self, features: pd.DataFrame) -> Dict:
        """
        预测涨跌概率
        
        Args:
            features: 特征数据
            
        Returns:
            概率分布
        """
        predictions = self.predict(features)
        
        # 计算统计量
        prob_up_30d = (predictions['return_30d'] > 0).mean() * 100
        prob_down_30d = (predictions['return_30d'] <= 0).mean() * 100
        expected_return_30d = predictions['return_30d'].mean() * 100
        
        prob_up_90d = (predictions['return_90d'] > 0).mean() * 100
        prob_down_90d = (predictions['return_90d'] <= 0).mean() * 100
        expected_return_90d = predictions['return_90d'].mean() * 100
        
        return {
            'prob_up_30d': prob_up_30d,
            'prob_down_30d': prob_down_30d,
            'expected_return_30d': expected_return_30d,
            'prob_up_90d': prob_up_90d,
            'prob_down_90d': prob_down_90d,
            'expected_return_90d': expected_return_90d
        }
    
    def get_feature_importance(self) -> pd.DataFrame:
        """
        获取特征重要性
        
        Returns:
            DataFrame with feature importance
        """
        if self.model_30d is None:
            raise ValueError("模型未训练")
        
        importance_30d = self.model_30d.feature_importances_
        importance_90d = self.model_90d.feature_importances_
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance_30d': importance_30d,
            'importance_90d': importance_90d
        })
        
        importance_df = importance_df.sort_values('importance_30d', ascending=False)
        
        return importance_df
