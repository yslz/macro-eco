"""
Base data collector with common functionality
"""
import aiohttp
import asyncio
import os
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import pandas as pd
from loguru import logger
from config.settings import settings

# Configure proxy support
def get_proxy_settings():
    """Get proxy settings from environment"""
    proxies = {}
    http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
    https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
    
    if http_proxy:
        proxies['http'] = http_proxy
    if https_proxy:
        proxies['https'] = https_proxy
    
    return proxies


class BaseCollector(ABC):
    """Base class for all data collectors"""
    
    def __init__(self, session: aiohttp.ClientSession = None):
        self.session = session
        self.max_retries = settings.MAX_RETRIES
        self.timeout = settings.REQUEST_TIMEOUT
        self.cache = {}
        self.cache_expiry = settings.CACHE_EXPIRY_SECONDS
        self.proxy = get_proxy_settings().get('https')
    
    async def fetch_with_retry(
        self,
        url: str,
        params: Dict = None,
        headers: Dict = None
    ) -> Optional[Dict]:
        """Fetch data with retry logic"""
        for attempt in range(self.max_retries):
            try:
                async with self.session.get(
                    url,
                    params=params,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                    proxy=self.proxy
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    elif response.status == 429:  # Rate limited
                        wait_time = 2 ** attempt  # Exponential backoff
                        logger.warning(f"Rate limited. Waiting {wait_time}s before retry...")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.error(f"HTTP error {response.status}: {await response.text()}")
                        return None
            except asyncio.TimeoutError:
                logger.error(f"Request timeout after {self.timeout}s")
            except Exception as e:
                logger.error(f"Request failed (attempt {attempt + 1}): {str(e)}")
            
            if attempt < self.max_retries - 1:
                await asyncio.sleep(2 ** attempt)
        
        return None
    
    def get_cache_key(self, symbol: str, timeframe: str) -> str:
        """Generate cache key"""
        return f"{symbol}:{timeframe}"
    
    def is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False
        
        cached_time, _ = self.cache[cache_key]
        return (datetime.now() - cached_time).total_seconds() < self.cache_expiry
    
    def get_from_cache(self, cache_key: str) -> Optional[pd.DataFrame]:
        """Get data from cache"""
        if self.is_cache_valid(cache_key):
            _, data = self.cache[cache_key]
            return data
        return None
    
    def set_cache(self, cache_key: str, data: pd.DataFrame):
        """Set data in cache"""
        self.cache[cache_key] = (datetime.now(), data)
    
    @abstractmethod
    async def collect(self, symbol: str, **kwargs) -> Optional[pd.DataFrame]:
        """Collect data for a symbol"""
        pass
    
    @abstractmethod
    async def collect_batch(self, symbols: List[str], **kwargs) -> Dict[str, pd.DataFrame]:
        """Collect data for multiple symbols"""
        pass
