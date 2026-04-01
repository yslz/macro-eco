"""
Macro Analysis Engine
Analyzes market data to generate insights and recommendations
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from loguru import logger
from scipy import stats


class LiquidityAnalyzer:
    """
    Global Liquidity Analysis
    Score: 0-100 (>70: loose, 50-70: neutral, <50: tight)
    """
    
    def __init__(self, lookback_days: int = 252):
        self.lookback_days = lookback_days
    
    def calculate_liquidity_score(
        self,
        fed_balance: float,
        move_index: float,
        sofr_rate: float,
        fed_funds_rate: float,
        hy_spread: float,
        ig_spread: float
    ) -> Tuple[float, Dict]:
        """
        Calculate composite liquidity score
        
        Returns:
            Tuple of (score, component_scores)
        """
        components = {}
        
        # 1. Fed Balance Sheet (weight: 25%)
        # Simplified: assume balance > 8T is loose
        fed_score = min(100, max(0, (fed_balance - 7000) / 2000 * 100))
        components['fed_balance'] = fed_score
        
        # 2. MOVE Index (weight: 20%) - inverse relationship
        # MOVE < 80: good, > 120: bad
        move_score = 100 - min(100, max(0, (move_index - 80) / 40 * 100))
        components['move_index'] = move_score
        
        # 3. SOFR vs Fed Funds (weight: 15%)
        # Spread should be near 0
        sofr_spread = sofr_rate - fed_funds_rate
        sofr_score = 100 - min(100, abs(sofr_spread) * 1000)  # Penalize large spreads
        components['sofr_spread'] = sofr_score
        
        # 4. Credit Spreads (weight: 20%)
        # HY spread < 300bps: good, > 500bps: bad
        credit_score = 100 - min(100, max(0, (hy_spread - 300) / 200 * 100))
        components['credit_spreads'] = credit_score
        
        # 5. HY-IG Spread (weight: 10%)
        # Normal: 200-300bps, Wide: > 400bps
        hy_ig_spread = hy_spread - ig_spread
        hy_ig_score = 100 - min(100, max(0, (hy_ig_spread - 200) / 200 * 100))
        components['hy_ig_spread'] = hy_ig_score
        
        # Calculate weighted score
        weights = {
            'fed_balance': 0.25,
            'move_index': 0.20,
            'sofr_spread': 0.15,
            'credit_spreads': 0.20,
            'hy_ig_spread': 0.10
        }
        
        score = sum(components[k] * weights[k] for k in components)
        
        return round(score, 2), components


class RiskSentimentAnalyzer:
    """
    Risk Sentiment Analysis
    Score: 0-100 (>70: risk-on, 40-70: neutral, <40: risk-off)
    """
    
    def __init__(self, lookback_days: int = 252):
        self.lookback_days = lookback_days
    
    def calculate_risk_sentiment(
        self,
        vix: float,
        hy_spread: float,
        usdjpy: float,
        copper_gold_ratio: float,
        btc_return_30d: float,
        em_flows_5d: float
    ) -> Tuple[float, Dict]:
        """
        Calculate composite risk sentiment score
        
        Returns:
            Tuple of (score, component_scores)
        """
        components = {}
        
        # 1. VIX (weight: 20%)
        # VIX < 15: risk-on, > 30: risk-off
        if vix < 15:
            vix_score = 100
        elif vix > 30:
            vix_score = 0
        else:
            vix_score = 100 - (vix - 15) / 15 * 100
        components['vix'] = vix_score
        
        # 2. High Yield Spread (weight: 20%)
        # HY spread < 300bps: risk-on, > 500bps: risk-off
        if hy_spread < 300:
            hy_score = 100
        elif hy_spread > 500:
            hy_score = 0
        else:
            hy_score = 100 - (hy_spread - 300) / 200 * 100
        components['hy_spread'] = hy_score
        
        # 3. USD/JPY (weight: 15%)
        # Higher = risk-on (carry trade)
        if usdjpy > 150:
            usdjpy_score = 100
        elif usdjpy < 140:
            usdjpy_score = 0
        else:
            usdjpy_score = (usdjpy - 140) / 10 * 100
        components['usdjpy'] = usdjpy_score
        
        # 4. Copper/Gold Ratio (weight: 15%)
        # Higher = growth expectations = risk-on
        # Use historical percentile if available, simplified here
        if copper_gold_ratio > 2.5:
            cg_score = 100
        elif copper_gold_ratio < 1.5:
            cg_score = 0
        else:
            cg_score = (copper_gold_ratio - 1.5) / 1.0 * 100
        components['copper_gold'] = cg_score
        
        # 5. Bitcoin 30d Return (weight: 15%)
        # Positive momentum = risk-on
        if btc_return_30d > 10:
            btc_score = 100
        elif btc_return_30d < -10:
            btc_score = 0
        else:
            btc_score = 50 + btc_return_30d * 5  # -10% to +10% maps to 0 to 100
        components['btc_momentum'] = btc_score
        
        # 6. EM Flows (weight: 15%)
        # Inflows = risk-on
        if em_flows_5d > 1000:  # $1B+ inflows
            em_score = 100
        elif em_flows_5d < -1000:  # $1B+ outflows
            em_score = 0
        else:
            em_score = 50 + em_flows_5d / 20  # -1000 to +1000 maps to 0 to 100
        components['em_flows'] = em_score
        
        # Calculate weighted score
        weights = {
            'vix': 0.20,
            'hy_spread': 0.20,
            'usdjpy': 0.15,
            'copper_gold': 0.15,
            'btc_momentum': 0.15,
            'em_flows': 0.15
        }
        
        score = sum(components[k] * weights[k] for k in components)
        
        return round(score, 2), components
    
    def determine_market_regime(self, risk_score: float, liquidity_score: float) -> str:
        """
        Determine market regime based on risk and liquidity
        
        Returns:
            Market regime string
        """
        if risk_score >= 70 and liquidity_score >= 50:
            return "risk_on"
        elif risk_score < 40 or liquidity_score < 50:
            return "risk_off"
        else:
            return "neutral"


class DollarFlowAnalyzer:
    """
    US Dollar Capital Flow Analysis
    """
    
    def analyze_dollar_trend(
        self,
        dxy_current: float,
        dxy_5d_ago: float,
        dxy_20d_ago: float,
        treasury_10y_current: float,
        treasury_10y_5d_ago: float,
        risk_sentiment: float
    ) -> Tuple[str, str, Dict]:
        """
        Analyze dollar trend and capital flows
        
        Returns:
            Tuple of (trend, flow_direction, analysis)
        """
        # Calculate changes
        dxy_5d_change = (dxy_current - dxy_5d_ago) / dxy_5d_ago * 100
        dxy_20d_change = (dxy_current - dxy_20d_ago) / dxy_20d_ago * 100
        yield_5d_change = treasury_10y_current - treasury_10y_5d_ago
        
        analysis = {
            'dxy_5d_change_pct': round(dxy_5d_change, 2),
            'dxy_20d_change_pct': round(dxy_20d_change, 2),
            'yield_5d_change_bps': round(yield_5d_change * 100, 1)
        }
        
        # Determine trend
        if dxy_5d_change > 1 and dxy_20d_change > 2:
            trend = "strengthening"
        elif dxy_5d_change < -1 and dxy_20d_change < -2:
            trend = "weakening"
        else:
            trend = "neutral"
        
        # Determine flow direction
        # Rising yields + strong dollar = capital inflow to US
        if yield_5d_change > 0.1 and dxy_5d_change > 0.5:
            flow_direction = "inflow_to_us"
        elif yield_5d_change < -0.1 and dxy_5d_change < -0.5:
            flow_direction = "outflow_from_us"
        elif risk_sentiment >= 70:
            flow_direction = "rotation_to_em"
        elif risk_sentiment < 40:
            flow_direction = "flight_to_safety_us"
        else:
            flow_direction = "mixed_rotation"
        
        return trend, flow_direction, analysis


class MacroAnalyzer:
    """
    Main macro analysis engine
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.liquidity_analyzer = LiquidityAnalyzer()
        self.risk_analyzer = RiskSentimentAnalyzer()
        self.dollar_analyzer = DollarFlowAnalyzer()
    
    def generate_daily_analysis(
        self,
        market_data: Dict[str, pd.DataFrame],
        economic_data: pd.DataFrame,
        derived_metrics: Dict
    ) -> Dict:
        """
        Generate comprehensive daily analysis
        
        Returns:
            Dictionary with analysis results
        """
        logger.info("Running macro analysis...")
        
        # Get current values from market data
        def get_latest_price(symbol_pattern: str) -> Optional[float]:
            for symbol, df in market_data.items():
                if symbol_pattern in symbol and not df.empty:
                    return df.iloc[-1]['close']
            return None
        
        def get_latest_value(series_pattern: str) -> Optional[float]:
            for symbol, df in market_data.items():
                if series_pattern in symbol and not df.empty:
                    return df.iloc[-1]['value'] if 'value' in df.columns else df.iloc[-1]['close']
            return None
        
        # Extract key metrics
        vix = get_latest_price('VIX') or 20
        dxy = get_latest_price('DXY') or 100
        usdjpy = get_latest_price('USDJPY') or 145
        gold = get_latest_price('GOLD') or 2000
        copper = get_latest_price('COPPER') or 3.8
        
        us10y = get_latest_value('DGS10') or 4.0
        us2y = get_latest_value('DGS2') or 4.5
        hy_spread = get_latest_value('BAMLH0A0HYM2') or 400
        ig_spread = get_latest_value('BAMLCC0A0CMTRIV') or 100
        
        # Calculate scores
        liquidity_score, liquidity_components = self.liquidity_analyzer.calculate_liquidity_score(
            fed_balance=8500,  # Should be fetched from FRED
            move_index=90,
            sofr_rate=5.33,
            fed_funds_rate=5.33,
            hy_spread=hy_spread,
            ig_spread=ig_spread
        )
        
        risk_score, risk_components = self.risk_analyzer.calculate_risk_sentiment(
            vix=vix,
            hy_spread=hy_spread,
            usdjpy=usdjpy,
            copper_gold_ratio=copper / gold if gold else 0.002,
            btc_return_30d=5.0,  # Should be calculated
            em_flows_5d=500  # Should be fetched
        )
        
        market_regime = self.risk_analyzer.determine_market_regime(risk_score, liquidity_score)
        
        dollar_trend, flow_direction, dollar_analysis = self.dollar_analyzer.analyze_dollar_trend(
            dxy_current=dxy,
            dxy_5d_ago=dxy * 0.99,  # Simplified
            dxy_20d_ago=dxy * 0.98,
            treasury_10y_current=us10y,
            treasury_10y_5d_ago=us10y - 0.05,
            risk_sentiment=risk_score
        )
        
        # Build analysis result
        analysis = {
            'analysis_date': datetime.now().strftime('%Y-%m-%d'),
            'market_regime': market_regime,
            'dollar_trend': dollar_trend,
            'liquidity_score': liquidity_score,
            'liquidity_components': liquidity_components,
            'risk_sentiment': risk_score,
            'risk_components': risk_components,
            'dollar_flow_direction': flow_direction,
            'dollar_analysis': dollar_analysis,
            'key_drivers': self.identify_key_drivers(risk_components, liquidity_components),
            'confidence_level': self.calculate_confidence(risk_components, liquidity_components)
        }
        
        logger.info(f"Analysis complete. Regime: {market_regime}, Liquidity: {liquidity_score}, Risk: {risk_score}")
        
        return analysis
    
    def identify_key_drivers(
        self,
        risk_components: Dict,
        liquidity_components: Dict
    ) -> List[str]:
        """Identify top 3 key market drivers"""
        drivers = []
        
        # Check risk components
        if risk_components.get('vix', 50) < 20:
            drivers.append("Low volatility supporting risk assets")
        elif risk_components.get('vix', 50) > 70:
            drivers.append("Elevated VIX indicating market stress")
        
        if risk_components.get('hy_spread', 50) < 30:
            drivers.append("Tight credit spreads favoring yield-seeking")
        elif risk_components.get('hy_spread', 50) > 70:
            drivers.append("Widening credit spreads signaling caution")
        
        # Check liquidity components
        if liquidity_components.get('fed_balance', 50) > 70:
            drivers.append("Fed balance sheet providing liquidity support")
        elif liquidity_components.get('fed_balance', 50) < 30:
            drivers.append("Fed QT draining system liquidity")
        
        return drivers[:3]
    
    def calculate_confidence(
        self,
        risk_components: Dict,
        liquidity_components: Dict
    ) -> float:
        """Calculate confidence level in analysis"""
        # Higher confidence when signals are aligned
        risk_std = pd.Series(list(risk_components.values())).std()
        liquidity_std = pd.Series(list(liquidity_components.values())).std()
        
        # Lower standard deviation = higher confidence
        avg_std = (risk_std + liquidity_std) / 2
        confidence = max(50, min(95, 100 - avg_std))
        
        return round(confidence, 1)
