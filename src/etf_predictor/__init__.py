"""
ETF 预测器模块
"""
from .data.etf_data_loader import ETFDataLoader
from .data.feature_engineer import FeatureEngineer
from .opencode.client import OpenCodeClient, get_opencode_client

# 可选导入
try:
    from .models.xgboost_model import XGBoostPredictor
except ImportError:
    XGBoostPredictor = None

try:
    from .probability.probability_calibration import ProbabilityCalibrator
except ImportError:
    ProbabilityCalibrator = None

__all__ = [
    'ETFDataLoader',
    'FeatureEngineer',
    'OpenCodeClient',
    'get_opencode_client',
    'XGBoostPredictor',
    'ProbabilityCalibrator'
]
