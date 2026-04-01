"""
CoinGecko cryptocurrency data collector
"""
import aiohttp
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger
from .base import BaseCollector
from config.settings import settings


class CoinGeckoCollector(BaseCollector):
    """CoinGecko collector for cryptocurrency data"""
    
    def __init__(self, session: aiohttp.ClientSession = None, api_key: str = None):
        super().__init__(session)
        self.api_key = api_key or settings.COINGECKO_API_KEY
        self.base_url = "https://api.coingecko.com/api/v3"
        
        # Rate limits: Free tier = 10-50 calls/min
        self.rate_limit_delay = 2  # seconds between calls for free tier
    
    async def collect(
        self,
        coin_id: str,
        days: int = 30,
        vs_currency: str = 'usd'
    ) -> Optional[pd.DataFrame]:
        """
        Collect cryptocurrency price data
        
        Args:
            coin_id: CoinGecko coin ID (e.g., 'bitcoin', 'ethereum')
            days: Number of days of historical data
            vs_currency: Currency for price quote
        
        Returns:
            DataFrame with OHLCV data
        """
        cache_key = self.get_cache_key(coin_id, f"{days}:{vs_currency}")
        
        # Check cache
        cached_data = self.get_from_cache(cache_key)
        if cached_data is not None:
            logger.debug(f"Cache hit for {coin_id}")
            return cached_data
        
        try:
            logger.debug(f"Fetching {coin_id} from CoinGecko...")
            
            url = f"{self.base_url}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': vs_currency,
                'days': days
            }
            
            if self.api_key:
                params['x-cg-demo-api-key'] = self.api_key
            
            data = await self.fetch_with_retry(url, params)
            
            if not data or 'prices' not in data:
                logger.warning(f"No data returned for {coin_id}")
                return None
            
            # Parse price data
            prices_df = pd.DataFrame(data['prices'], columns=['timestamp', 'price'])
            prices_df['timestamp'] = pd.to_datetime(prices_df['timestamp'], unit='ms')
            
            # Parse volume data
            volumes_df = pd.DataFrame(data['total_volumes'], columns=['timestamp', 'volume'])
            volumes_df['timestamp'] = pd.to_datetime(volumes_df['timestamp'], unit='ms')
            
            # Merge price and volume
            df = pd.merge(prices_df, volumes_df, on='timestamp', how='inner')
            
            # Add OHLC by resampling
            df = df.set_index('timestamp')
            df = df.resample('1D').agg({
                'price': 'ohlc',
                'volume': 'sum'
            })
            df.columns = ['open', 'high', 'low', 'close', 'volume']
            df = df.reset_index()
            
            # Add symbol
            df['symbol'] = coin_id.upper()
            df['timestamp'] = df['date']
            
            # Cache result
            self.set_cache(cache_key, df)
            
            logger.info(f"Successfully fetched {len(df)} records for {coin_id}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching {coin_id}: {str(e)}")
            return None
    
    async def collect_batch(
        self,
        coin_ids: List[str],
        days: int = 30,
        vs_currency: str = 'usd'
    ) -> Dict[str, pd.DataFrame]:
        """
        Collect data for multiple cryptocurrencies
        
        Note: CoinGecko has strict rate limits on free tier,
        so we add delays between requests
        """
        logger.info(f"Fetching batch data for {len(coin_ids)} cryptocurrencies...")
        
        results = {}
        
        for i, coin_id in enumerate(coin_ids):
            # Add rate limit delay
            if i > 0:
                await asyncio.sleep(self.rate_limit_delay)
            
            df = await self.collect(coin_id, days, vs_currency)
            if df is not None:
                results[coin_id] = df
        
        logger.info(f"Batch fetch complete. Success: {len(results)}/{len(coin_ids)}")
        return results
    
    async def get_current_price(
        self,
        coin_ids: List[str],
        vs_currencies: List[str] = ['usd']
    ) -> Optional[Dict]:
        """
        Get current prices for multiple cryptocurrencies
        
        Args:
            coin_ids: List of CoinGecko coin IDs
            vs_currencies: List of currencies
        
        Returns:
            Dictionary of current prices
        """
        try:
            url = f"{self.base_url}/simple/price"
            params = {
                'ids': ','.join(coin_ids),
                'vs_currencies': ','.join(vs_currencies),
                'include_24hr_vol': 'true',
                'include_24hr_change': 'true',
                'include_market_cap': 'true'
            }
            
            data = await self.fetch_with_retry(url, params)
            return data
            
        except Exception as e:
            logger.error(f"Error getting current prices: {str(e)}")
            return None
    
    async def get_global_stats(self) -> Optional[Dict]:
        """Get cryptocurrency market global statistics"""
        try:
            url = f"{self.base_url}/global"
            data = await self.fetch_with_retry(url)
            return data.get('data', {}) if data else None
        except Exception as e:
            logger.error(f"Error getting global stats: {str(e)}")
            return None
