"""
AlphaVantage data collector - Alternative to Yahoo Finance
"""
import aiohttp
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
from loguru import logger
from .base import BaseCollector
from config.settings import settings


class AlphaVantageCollector(BaseCollector):
    """AlphaVantage data collector for market prices"""
    
    def __init__(self, session: aiohttp.ClientSession = None, api_key: str = None):
        super().__init__(session)
        self.api_key = api_key or settings.ALPHAVANTAGE_API_KEY
        self.base_url = "https://www.alphavantage.co/query"
        
        # Rate limits: Free tier = 5 requests per minute, 500 per day
        self.rate_limit_delay = 12  # seconds between calls
    
    async def collect(
        self,
        symbol: str,
        outputsize: str = "compact"  # compact=100 points, full=20 years
    ) -> Optional[pd.DataFrame]:
        """
        Collect market data from AlphaVantage
        
        Args:
            symbol: Trading symbol (e.g., 'SPY', 'GLD', 'USO')
            outputsize: Data size (compact/full)
        
        Returns:
            DataFrame with OHLCV data
        """
        if not self.api_key:
            logger.error("AlphaVantage API key not provided")
            return None
        
        cache_key = self.get_cache_key(symbol, f"daily:{outputsize}")
        
        # Check cache
        cached_data = self.get_from_cache(cache_key)
        if cached_data is not None:
            logger.debug(f"Cache hit for {symbol}")
            return cached_data
        
        try:
            logger.debug(f"Fetching {symbol} from AlphaVantage...")
            
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': symbol,
                'apikey': self.api_key,
                'outputsize': outputsize
            }
            
            data = await self.fetch_with_retry(self.base_url, params)
            
            if not data:
                logger.warning(f"No data returned for {symbol}")
                return None
            
            # Check for API error
            if 'Error Message' in data:
                logger.error(f"AlphaVantage error: {data['Error Message']}")
                return None
            
            if 'Note' in data:
                logger.warning(f"AlphaVantage rate limit: {data['Note']}")
                return None
            
            # Extract time series data
            time_series = data.get('Time Series (Daily)', {})
            
            if not time_series:
                logger.warning(f"No time series data for {symbol}")
                return None
            
            # Convert to DataFrame
            df_data = []
            for date, values in time_series.items():
                df_data.append({
                    'date': datetime.strptime(date, '%Y-%m-%d'),
                    'open': float(values.get('1. open', 0)),
                    'high': float(values.get('2. high', 0)),
                    'low': float(values.get('3. low', 0)),
                    'close': float(values.get('4. close', 0)),
                    'volume': int(values.get('5. volume', 0))
                })
            
            df = pd.DataFrame(df_data)
            df = df.sort_values('date')
            
            # Add symbol
            df['symbol'] = symbol
            df['timestamp'] = df['date']
            
            # Cache result
            self.set_cache(cache_key, df)
            
            logger.info(f"Successfully fetched {len(df)} records for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {str(e)}")
            return None
    
    async def collect_batch(
        self,
        symbols: List[str],
        outputsize: str = "compact"
    ) -> Dict[str, pd.DataFrame]:
        """
        Collect data for multiple symbols
        
        Note: AlphaVantage has strict rate limits (5/min), so we add delays
        """
        logger.info(f"Fetching batch data for {len(symbols)} symbols from AlphaVantage...")
        
        results = {}
        
        for i, symbol in enumerate(symbols):
            # Add rate limit delay (5 requests per minute)
            if i > 0:
                await asyncio.sleep(self.rate_limit_delay)
            
            df = await self.collect(symbol, outputsize)
            if df is not None:
                results[symbol] = df
            
            # Stop if we hit rate limit
            if i > 3:  # Max 4 symbols per run
                logger.warning("Reached AlphaVantage rate limit, stopping batch collection")
                break
        
        logger.info(f"Batch fetch complete. Success: {len(results)}/{len(symbols)}")
        return results
    
    async def get_currency_exchange(
        self,
        from_currency: str,
        to_currency: str
    ) -> Optional[float]:
        """Get current currency exchange rate"""
        try:
            params = {
                'function': 'CURRENCY_EXCHANGE_RATE',
                'from_currency': from_currency,
                'to_currency': to_currency,
                'apikey': self.api_key
            }
            
            data = await self.fetch_with_retry(self.base_url, params)
            
            if data and 'Realtime Currency Exchange Rate' in data:
                rate = data['Realtime Currency Exchange Rate']['5. Exchange Rate']
                return float(rate)
            
            return None
        except Exception as e:
            logger.error(f"Error getting exchange rate: {str(e)}")
            return None
