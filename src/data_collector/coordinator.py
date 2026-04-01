"""
Main data collection coordinator
"""
import asyncio
import aiohttp
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from loguru import logger
from config.settings import settings

from .yahoo import YahooFinanceCollector
from .fred import FREDCollector
from .crypto import CoinGeckoCollector
from .config import ASSETS, ECONOMIC_INDICATORS, AssetClass
from .database import get_db_session, MarketPrice, EconomicIndicator


class DataCollectionCoordinator:
    """
    Coordinates data collection from all sources
    """
    
    def __init__(self):
        self.session = None
        self.yahoo_collector = None
        self.fred_collector = None
        self.crypto_collector = None
        self._initialized = False
    
    async def initialize(self):
        """Initialize collectors and HTTP session"""
        if self._initialized:
            return
        
        logger.info("Initializing data collectors...")
        
        # Create HTTP session
        self.session = aiohttp.ClientSession()
        
        # Initialize collectors
        self.yahoo_collector = YahooFinanceCollector(self.session)
        self.fred_collector = FREDCollector()
        self.crypto_collector = CoinGeckoCollector(self.session)
        
        self._initialized = True
        logger.info("Data collectors initialized")
    
    async def close(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
        self._initialized = False
    
    async def collect_all_market_prices(
        self,
        period: str = "3mo"
    ) -> Dict[str, pd.DataFrame]:
        """
        Collect market prices for all configured assets
        
        Returns:
            Dictionary mapping symbol to DataFrame
        """
        if not self._initialized:
            await self.initialize()
        
        logger.info("Collecting market prices for all assets...")
        
        all_data = {}
        
        # Group assets by source for efficient collection
        yahoo_symbols = []
        crypto_ids = []
        fred_series = []
        
        for symbol, config in ASSETS.items():
            if config.source == 'yahoo' and config.yahoo_symbol:
                yahoo_symbols.append(config.yahoo_symbol)
            elif config.source == 'coingecko' and config.coingecko_id:
                crypto_ids.append(config.coingecko_id)
            elif config.source == 'fred' and config.fred_series:
                fred_series.append(config.fred_series)
        
        # Collect from each source in parallel
        tasks = []
        
        if yahoo_symbols:
            tasks.append(self.yahoo_collector.collect_batch(yahoo_symbols, period))
        
        if crypto_ids:
            tasks.append(self.crypto_collector.collect_batch(crypto_ids, days=90))
        
        if fred_series:
            tasks.append(self.fred_collector.collect_batch(fred_series))
        
        # Execute all collections
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for result in results:
            if isinstance(result, dict):
                all_data.update(result)
            elif isinstance(result, Exception):
                logger.error(f"Collection task failed: {str(result)}")
        
        logger.info(f"Market price collection complete. Total assets: {len(all_data)}")
        return all_data
    
    async def collect_economic_indicators(
        self,
        months_back: int = 24
    ) -> pd.DataFrame:
        """
        Collect all economic indicators
        
        Returns:
            Combined DataFrame with all indicators
        """
        if not self._initialized:
            await self.initialize()
        
        logger.info(f"Collecting economic indicators for the past {months_back} months...")
        
        df = await self.fred_collector.collect_economic_indicators(
            ECONOMIC_INDICATORS,
            months_back
        )
        
        logger.info(f"Economic indicators collection complete. Total records: {len(df)}")
        return df
    
    async def collect_daily_data(self) -> Dict:
        """
        Collect all daily data (main entry point)
        
        Returns:
            Dictionary with all collected data
        """
        logger.info("Starting daily data collection...")
        start_time = datetime.now()
        
        try:
            # Collect market prices
            market_data = await self.collect_all_market_prices()
            
            # Collect economic indicators
            economic_data = await self.collect_economic_indicators()
            
            # Calculate derived metrics
            derived_metrics = self.calculate_derived_metrics(market_data)
            
            elapsed = (datetime.now() - start_time).total_seconds()
            logger.info(f"Daily data collection complete in {elapsed:.2f}s")
            
            return {
                'market_data': market_data,
                'economic_data': economic_data,
                'derived_metrics': derived_metrics,
                'collection_time': datetime.now()
            }
            
        except Exception as e:
            logger.error(f"Daily data collection failed: {str(e)}")
            raise
    
    def calculate_derived_metrics(
        self,
        market_data: Dict[str, pd.DataFrame]
    ) -> Dict[str, float]:
        """
        Calculate derived metrics from market data
        
        Returns:
            Dictionary of calculated metrics
        """
        metrics = {}
        
        # Get latest values helper
        def get_latest(symbol_key: str, column: str = 'close') -> Optional[float]:
            for symbol, df in market_data.items():
                if symbol.startswith(symbol_key) and not df.empty:
                    return df.iloc[-1][column]
            return None
        
        # Yield curve spreads
        us10y = get_latest('DGS10', 'value')
        us2y = get_latest('DGS2', 'value')
        us30y = get_latest('DGS30', 'value')
        tips10y = get_latest('DFII10', 'value')
        
        if us10y and us2y:
            metrics['spread_10y_2y'] = us10y - us2y
        
        if us30y and us10y:
            metrics['spread_30y_10y'] = us30y - us10y
        
        if us10y and tips10y:
            metrics['breakeven_inflation_10y'] = us10y - tips10y
        
        # Credit spreads
        hy_oas = get_latest('BAMLH0A0HYM2', 'value')
        ig_oas = get_latest('BAMLCC0A0CMTRIV', 'value')
        
        if hy_oas and ig_oas:
            metrics['credit_spread_hy_ig'] = hy_oas - ig_oas
        
        # Commodity ratios
        gold = get_latest('GC=F')
        silver = get_latest('SI=F')
        
        if gold and silver:
            metrics['gold_silver_ratio'] = gold / silver
        
        logger.info(f"Calculated {len(metrics)} derived metrics")
        return metrics
    
    async def save_to_database(self, data: Dict):
        """
        Save collected data to database
        
        Args:
            data: Dictionary of collected data
        """
        logger.info("Saving data to database...")
        
        session = get_db_session()
        
        try:
            # Save market prices
            for symbol, df in data.get('market_data', {}).items():
                if df.empty:
                    continue
                
                for _, row in df.iterrows():
                    record = MarketPrice(
                        symbol=symbol,
                        asset_class='unknown',  # Should be determined from config
                        timestamp=row.get('timestamp', datetime.now()),
                        open=row.get('open'),
                        high=row.get('high'),
                        low=row.get('low'),
                        close=row.get('close'),
                        volume=row.get('volume'),
                        source='yahoo'
                    )
                    session.add(record)
            
            # Save economic indicators
            economic_df = data.get('economic_data')
            if economic_df is not None and not economic_df.empty:
                for _, row in economic_df.iterrows():
                    record = EconomicIndicator(
                        indicator_code=row.get('indicator_code', ''),
                        indicator_name=row.get('indicator_name', ''),
                        country=row.get('country', 'US'),
                        release_date=row.get('date'),
                        actual_value=row.get('value'),
                        source='fred'
                    )
                    session.add(record)
            
            session.commit()
            logger.info(f"Successfully saved data to database")
            
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to save data to database: {str(e)}")
            raise
        finally:
            session.close()


# Convenience function for standalone usage
async def run_daily_collection():
    """Run daily data collection"""
    coordinator = DataCollectionCoordinator()
    
    try:
        data = await coordinator.collect_daily_data()
        await coordinator.save_to_database(data)
        return data
    finally:
        await coordinator.close()


if __name__ == "__main__":
    # Test run
    import asyncio
    
    async def main():
        data = await run_daily_collection()
        print(f"Collection complete. Assets: {len(data['market_data'])}")
    
    asyncio.run(main())
