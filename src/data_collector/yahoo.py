"""
Yahoo Finance data collector
"""
import yfinance as yf
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger
from .base import BaseCollector


class YahooFinanceCollector(BaseCollector):
    """Yahoo Finance data collector for market prices"""
    
    def __init__(self, session=None):
        super().__init__(session)
    
    async def collect(
        self,
        symbol: str,
        period: str = "1mo",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Collect market data from Yahoo Finance
        
        Args:
            symbol: Yahoo Finance ticker symbol
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            DataFrame with OHLCV data
        """
        cache_key = self.get_cache_key(symbol, f"{period}:{interval}")
        
        # Check cache first
        cached_data = self.get_from_cache(cache_key)
        if cached_data is not None:
            logger.debug(f"Cache hit for {symbol}")
            return cached_data
        
        try:
            logger.debug(f"Fetching {symbol} from Yahoo Finance...")
            ticker = yf.Ticker(symbol)
            
            # Download historical data
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"No data returned for {symbol}")
                return None
            
            # Reset index to get date as column
            df = df.reset_index()
            
            # Standardize column names
            df.columns = df.columns.str.lower()
            
            # Add symbol and timestamp columns
            df['symbol'] = symbol
            df['timestamp'] = pd.to_datetime(df['date'])
            
            # Cache the result
            self.set_cache(cache_key, df)
            
            logger.info(f"Successfully fetched {len(df)} records for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {str(e)}")
            return None
    
    async def collect_batch(
        self,
        symbols: List[str],
        period: str = "1mo",
        interval: str = "1d"
    ) -> Dict[str, pd.DataFrame]:
        """
        Collect data for multiple symbols
        
        Returns:
            Dictionary mapping symbol to DataFrame
        """
        logger.info(f"Fetching batch data for {len(symbols)} symbols...")
        
        results = {}
        
        # Yahoo Finance doesn't support true batch requests, so we sequentialize
        for symbol in symbols:
            df = await self.collect(symbol, period, interval)
            if df is not None:
                results[symbol] = df
        
        logger.info(f"Batch fetch complete. Success: {len(results)}/{len(symbols)}")
        return results
    
    def get_ticker_info(self, symbol: str) -> Dict:
        """Get ticker information"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            return {
                'symbol': symbol,
                'name': info.get('shortName', ''),
                'type': info.get('quoteType', ''),
                'currency': info.get('currency', 'USD'),
                'exchange': info.get('exchange', ''),
            }
        except Exception as e:
            logger.error(f"Error getting ticker info for {symbol}: {str(e)}")
            return {}
