"""
Alpha Vantage Data Collector - Direct API calls using requests
替代 Yahoo Finance 的解决方案
"""
import requests
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime
from loguru import logger
from config.settings import settings


class AlphaVantageDirectCollector:
    """
    Alpha Vantage 数据采集器 - 直接使用 requests 库
    不依赖 yfinance，避免代理问题
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.ALPHAVANTAGE_API_KEY
        self.base_url = "https://www.alphavantage.co/query"
        
        # 设置代理
        self.proxies = {
            'http': 'http://127.0.0.1:7890',
            'https': 'http://127.0.0.1:7890'
        }
        
        # Rate limits: 5 次/分钟
        self.rate_limit_delay = 12  # 秒
    
    def get_daily_time_series(
        self,
        symbol: str,
        outputsize: str = "compact"
    ) -> Optional[pd.DataFrame]:
        """
        获取日线数据
        
        Args:
            symbol: 交易标的
            outputsize: compact(100 点) / full(20 年)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            logger.debug(f"Fetching {symbol} from Alpha Vantage...")
            
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': symbol,
                'apikey': self.api_key,
                'outputsize': outputsize
            }
            
            response = requests.get(
                self.base_url,
                params=params,
                timeout=10,
                proxies=self.proxies
            )
            
            if response.status_code != 200:
                logger.error(f"HTTP error {response.status_code} for {symbol}")
                return None
            
            data = response.json()
            
            # 检查错误
            if 'Error Message' in data:
                logger.error(f"Alpha Vantage error: {data['Error Message']}")
                return None
            
            if 'Note' in data:
                logger.warning(f"Alpha Vantage rate limit: {data['Note']}")
                return None
            
            time_series = data.get('Time Series (Daily)', {})
            
            if not time_series:
                logger.warning(f"No time series data for {symbol}")
                return None
            
            # 转换为 DataFrame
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
            
            # 添加 symbol
            df['symbol'] = symbol
            df['timestamp'] = df['date']
            
            logger.info(f"Successfully fetched {len(df)} records for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {str(e)}")
            return None
    
    def get_quote(self, symbol: str) -> Optional[Dict]:
        """
        获取实时报价
        
        Returns:
            Dictionary with quote data
        """
        try:
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': symbol,
                'apikey': self.api_key
            }
            
            response = requests.get(
                self.base_url,
                params=params,
                timeout=10,
                proxies=self.proxies
            )
            
            if response.status_code == 200:
                data = response.json()
                quote = data.get('Global Quote', {})
                
                if quote:
                    return {
                        'symbol': symbol,
                        'price': float(quote.get('05. price', 0)),
                        'change': float(quote.get('09. change', 0)),
                        'change_percent': quote.get('10. change percent', '0%'),
                        'volume': int(quote.get('06. volume', 0)),
                        'high': float(quote.get('03. high', 0)),
                        'low': float(quote.get('04. low', 0)),
                        'open': float(quote.get('02. open', 0)),
                        'previous_close': float(quote.get('01. open', 0))
                    }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting quote for {symbol}: {str(e)}")
            return None
    
    def get_batch_quotes(
        self,
        symbols: List[str]
    ) -> Dict[str, Dict]:
        """
        批量获取报价 (注意 rate limit)
        
        Returns:
            Dictionary mapping symbol to quote data
        """
        logger.info(f"Fetching quotes for {len(symbols)} symbols...")
        
        results = {}
        
        for i, symbol in enumerate(symbols):
            # 添加 rate limit 延迟
            if i > 0:
                import time
                time.sleep(self.rate_limit_delay)
            
            quote = self.get_quote(symbol)
            if quote:
                results[symbol] = quote
                logger.info(f"✅ {symbol}: ${quote['price']:.2f}")
            else:
                logger.warning(f"❌ {symbol}: 无数据")
            
            # 最多获取 4 个 (避免触发 rate limit)
            if i >= 3:
                logger.warning("Reached rate limit, stopping...")
                break
        
        return results
    
    def get_currency_exchange_rate(
        self,
        from_currency: str,
        to_currency: str
    ) -> Optional[float]:
        """获取汇率"""
        try:
            params = {
                'function': 'CURRENCY_EXCHANGE_RATE',
                'from_currency': from_currency,
                'to_currency': to_currency,
                'apikey': self.api_key
            }
            
            response = requests.get(
                self.base_url,
                params=params,
                timeout=10,
                proxies=self.proxies
            )
            
            if response.status_code == 200:
                data = response.json()
                rate_data = data.get('Realtime Currency Exchange Rate', {})
                
                if rate_data:
                    rate = rate_data.get('5. Exchange Rate', '0')
                    return float(rate)
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting exchange rate: {str(e)}")
            return None


# 便利函数
def collect_market_data_with_alpha_vantage() -> Dict:
    """
    使用 Alpha Vantage 收集完整市场数据
    
    Returns:
        Dictionary with all market data
    """
    collector = AlphaVantageDirectCollector()
    
    # 定义要获取的标的
    market_symbols = {
        'equity': ['SPY', 'QQQ', 'IWM', 'DIA'],  # 美股 ETF
        'sector': ['XLK', 'XLF', 'XLE', 'XLV', 'XLY'],  # 行业 ETF
        'international': ['EEM', 'VWO', 'FXE', 'EWJ'],  # 国际/新兴市场
        'bonds': ['TLT', 'IEF', 'SHY', 'HYG', 'LQD'],  # 债券 ETF
        'commodities': ['GLD', 'SLV', 'USO', 'DBA'],  # 商品 ETF
        'volatility': ['VIXY', 'UVXY'],  # 波动率 ETF
        'crypto': ['COIN'],  # 加密货币相关股票
    }
    
    all_data = {
        'quotes': {},
        'time_series': {},
        'timestamp': datetime.now()
    }
    
    print("\n📊 使用 Alpha Vantage 收集市场数据...")
    print("-" * 70)
    
    # 获取报价数据 (限制在 4 个以内以避免 rate limit)
    key_symbols = ['SPY', 'QQQ', 'GLD', 'TLT']
    quotes = collector.get_batch_quotes(key_symbols)
    all_data['quotes'] = quotes
    
    # 获取时间序列数据 (用于分析)
    for category, symbols in market_symbols.items():
        print(f"\n获取 {category} 数据...")
        for symbol in symbols[:2]:  # 每个类别最多 2 个
            df = collector.get_daily_time_series(symbol)
            if df is not None and not df.empty:
                all_data['time_series'][symbol] = df
                latest = df.iloc[-1]['close']
                print(f"  ✅ {symbol}: ${latest:.2f}")
    
    print("\n" + "=" * 70)
    print(f"✅ 数据收集完成！共获取 {len(all_data['time_series'])} 个标的")
    print("=" * 70)
    
    return all_data


if __name__ == "__main__":
    # 测试运行
    data = collect_market_data_with_alpha_vantage()
    
    # 显示结果
    print("\n📈 最新市场数据")
    print("-" * 70)
    
    for symbol, quote in data['quotes'].items():
        print(f"{symbol}: ${quote['price']:.2f} ({quote['change_percent']})")
