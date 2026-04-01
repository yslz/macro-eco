"""
概率校准模块
使用 Platt Scaling 或 Isotonic Regression 校准预测概率
"""
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.isotonic import IsotonicRegression
from typing import Dict, Tuple
from loguru import logger


class ProbabilityCalibrator:
    """概率校准器"""
    
    def __init__(self, method: str = 'isotonic'):
        """
        初始化校准器
        
        Args:
            method: 'platt' 或 'isotonic'
        """
        self.method = method
        self.calibrators_30d = {}
        self.calibrators_90d = {}
    
    def fit(self, predictions_30d: np.ndarray, 
            actuals_30d: np.ndarray,
            predictions_90d: np.ndarray,
            actuals_90d: np.ndarray):
        """
        拟合校准器
        
        Args:
            predictions_30d: 30 天预测收益率
            actuals_30d: 30 天实际收益率
            predictions_90d: 90 天预测收益率
            actuals_90d: 90 天实际收益率
        """
        logger.info(f"拟合概率校准器 (method={self.method})")
        
        # 30 天校准
        self.calibrators_30d = self._fit_calibrator(
            predictions_30d, actuals_30d
        )
        
        # 90 天校准
        self.calibrators_90d = self._fit_calibrator(
            predictions_90d, actuals_90d
        )
        
        logger.info("概率校准器拟合完成")
    
    def _fit_calibrator(self, predictions: np.ndarray, 
                       actuals: np.ndarray) -> Dict:
        """
        拟合单个校准器
        
        Returns:
            校准器字典
        """
        calibrators = {}
        
        # 转换为二分类问题 (上涨/下跌)
        binary_actuals = (actuals > 0).astype(int)
        
        # 使用 Isotonic Regression 校准
        if self.method == 'isotonic':
            # 上涨概率校准
            iso_up = IsotonicRegression(out_of_bounds='clip')
            iso_up.fit(predictions, binary_actuals)
            calibrators['up'] = iso_up
        
        return calibrators
    
    def calibrate(self, predictions_30d: np.ndarray,
                 predictions_90d: np.ndarray) -> Dict:
        """
        校准预测概率
        
        Args:
            predictions_30d: 30 天预测
            predictions_90d: 90 天预测
            
        Returns:
            校准后的概率
        """
        if not self.calibrators_30d:
            logger.warning("校准器未拟合，返回原始概率")
            return self._raw_probability(predictions_30d, predictions_90d)
        
        # 校准 30 天概率
        if 'up' in self.calibrators_30d:
            prob_up_30d = self.calibrators_30d['up'].predict(predictions_30d)
        else:
            prob_up_30d = (predictions_30d > 0).astype(float)
        
        # 校准 90 天概率
        if 'up' in self.calibrators_90d:
            prob_up_90d = self.calibrators_90d['up'].predict(predictions_90d)
        else:
            prob_up_90d = (predictions_90d > 0).astype(float)
        
        # 限制在 [0, 1] 范围
        prob_up_30d = np.clip(prob_up_30d, 0, 1)
        prob_up_90d = np.clip(prob_up_90d, 0, 1)
        
        return {
            'prob_up_30d': prob_up_30d.mean() * 100,
            'prob_down_30d': (1 - prob_up_30d).mean() * 100,
            'expected_return_30d': predictions_30d.mean() * 100,
            'prob_up_90d': prob_up_90d.mean() * 100,
            'prob_down_90d': (1 - prob_up_90d).mean() * 100,
            'expected_return_90d': predictions_90d.mean() * 100
        }
    
    def _raw_probability(self, predictions_30d: np.ndarray,
                        predictions_90d: np.ndarray) -> Dict:
        """返回原始概率 (未校准)"""
        return {
            'prob_up_30d': (predictions_30d > 0).mean() * 100,
            'prob_down_30d': (predictions_30d <= 0).mean() * 100,
            'expected_return_30d': predictions_30d.mean() * 100,
            'prob_up_90d': (predictions_90d > 0).mean() * 100,
            'prob_down_90d': (predictions_90d <= 0).mean() * 100,
            'expected_return_90d': predictions_90d.mean() * 100
        }
    
    def evaluate_calibration(self, predicted_probs: np.ndarray,
                           actual_outcomes: np.ndarray) -> Dict:
        """
        评估校准质量
        
        Args:
            predicted_probs: 预测概率
            actual_outcomes: 实际结果 (0/1)
            
        Returns:
            校准评估指标
        """
        # Brier Score (越小越好)
        brier_score = np.mean((predicted_probs - actual_outcomes) ** 2)
        
        # 校准误差
        calibration_error = np.abs(predicted_probs.mean() - actual_outcomes.mean())
        
        return {
            'brier_score': brier_score,
            'calibration_error': calibration_error
        }
