"""
FRED (Federal Reserve Economic Data) collector
"""
from fredapi import Fred
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
from loguru import logger
from .base import BaseCollector
from config.settings import settings


class FREDCollector(BaseCollector):
    """FRED data collector for economic indicators and treasury yields"""
    
    def __init__(self, api_key: str = None):
        super().__init__()
        self.api_key = api_key or settings.FRED_API_KEY
        
        if not self.api_key:
            logger.warning("FRED API key not provided. Some features may not work.")
            self.fred = None
        else:
            self.fred = Fred(api_key=self.api_key)
    
    async def collect(
        self,
        series_id: str,
        start_date: str = None,
        end_date: str = None
    ) -> Optional[pd.DataFrame]:
        """
        Collect economic data series from FRED
        
        Args:
            series_id: FRED series ID (e.g., 'DGS10' for 10Y Treasury)
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
        
        Returns:
            DataFrame with date and value columns
        """
        if not self.fred:
            logger.error("FRED client not initialized (missing API key)")
            return None
        
        cache_key = self.get_cache_key(series_id, f"{start_date}:{end_date}")
        
        # Check cache
        cached_data = self.get_from_cache(cache_key)
        if cached_data is not None:
            logger.debug(f"Cache hit for FRED series {series_id}")
            return cached_data
        
        try:
            logger.debug(f"Fetching FRED series {series_id}...")
            
            # Fetch data
            df = self.fred.get_series(
                series_id,
                observation_start=start_date,
                observation_end=end_date
            )
            
            if df.empty:
                logger.warning(f"No data returned for FRED series {series_id}")
                return None
            
            # Convert to DataFrame
            df = df.reset_index()
            df.columns = ['date', 'value']
            
            # Add metadata
            df['symbol'] = series_id
            df['timestamp'] = pd.to_datetime(df['date'])
            
            # Get series info
            try:
                series_info = self.fred.get_series_info(series_id)
                df['units'] = series_info.units
                df['frequency'] = series_info.frequency
            except:
                pass
            
            # Cache result
            self.set_cache(cache_key, df)
            
            logger.info(f"Successfully fetched {len(df)} observations for {series_id}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching FRED series {series_id}: {str(e)}")
            return None
    
    async def collect_batch(
        self,
        series_ids: List[str],
        start_date: str = None,
        end_date: str = None
    ) -> Dict[str, pd.DataFrame]:
        """
        Collect multiple FRED series
        
        Returns:
            Dictionary mapping series_id to DataFrame
        """
        logger.info(f"Fetching batch data for {len(series_ids)} FRED series...")
        
        results = {}
        
        for series_id in series_ids:
            df = await self.collect(series_id, start_date, end_date)
            if df is not None:
                results[series_id] = df
        
        logger.info(f"Batch fetch complete. Success: {len(results)}/{len(series_ids)}")
        return results
    
    async def collect_economic_indicators(
        self,
        indicators: Dict[str, Dict],
        months_back: int = 24
    ) -> pd.DataFrame:
        """
        Collect economic indicators with surprise analysis
        
        Args:
            indicators: Dictionary of indicator configurations
            months_back: How many months of data to fetch
        
        Returns:
            Combined DataFrame with all indicators
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months_back * 30)
        
        all_data = []
        
        for code, config in indicators.items():
            series_id = config.get('fred_series')
            if not series_id:
                continue
            
            df = await self.collect(
                series_id,
                start_date=start_date.strftime('%Y-%m-%d'),
                end_date=end_date.strftime('%Y-%m-%d')
            )
            
            if df is not None:
                df['indicator_code'] = code
                df['indicator_name'] = config.get('name', '')
                df['country'] = config.get('country', 'US')
                df['importance'] = config.get('importance', 'medium')
                all_data.append(df)
        
        if all_data:
            return pd.concat(all_data, ignore_index=True)
        return pd.DataFrame()
    
    def calculate_yield_curve_spreads(
        self,
        treasury_data: Dict[str, pd.DataFrame]
    ) -> Dict[str, float]:
        """
        Calculate yield curve spreads
        
        Args:
            treasury_data: Dictionary of treasury yield DataFrames
        
        Returns:
            Dictionary of spread calculations
        """
        spreads = {}
        
        # Get latest values
        latest = {}
        for series_id, df in treasury_data.items():
            if not df.empty:
                latest[series_id] = df.iloc[-1]['value']
        
        if not latest:
            return spreads
        
        # Calculate spreads
        if 'DGS10' in latest and 'DGS2' in latest:
            spreads['10Y-2Y'] = latest['DGS10'] - latest['DGS2']
        
        if 'DGS30' in latest and 'DGS10' in latest:
            spreads['30Y-10Y'] = latest['DGS30'] - latest['DGS10']
        
        if 'DGS10' in latest and 'DFII10' in latest:
            spreads['10Y_Breakeven'] = latest['DGS10'] - latest['DFII10']
        
        return spreads
