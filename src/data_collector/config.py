"""
Data source configuration and symbol mappings
"""
from typing import Dict, List
from dataclasses import dataclass
from enum import Enum


class AssetClass(Enum):
    FX = "fx"
    COMMODITY = "commodity"
    PRECIOUS_METAL = "precious_metal"
    CRYPTO = "crypto"
    BOND = "bond"
    EQUITY = "equity"


@dataclass
class DataSource:
    symbol: str
    asset_class: AssetClass
    source: str
    name: str
    yahoo_symbol: str = None
    fred_series: str = None
    coingecko_id: str = None


# Asset class definitions
ASSETS = {
    # Foreign Exchange
    'DXY': DataSource(
        symbol='DXY',
        asset_class=AssetClass.FX,
        source='fred',
        name='US Dollar Index',
        yahoo_symbol='DX-Y.NYB',
        fred_series='DTWEXBGS'
    ),
    'EURUSD': DataSource(
        symbol='EURUSD',
        asset_class=AssetClass.FX,
        source='yahoo',
        name='Euro/US Dollar',
        yahoo_symbol='EURUSD=X'
    ),
    'USDJPY': DataSource(
        symbol='USDJPY',
        asset_class=AssetClass.FX,
        source='yahoo',
        name='US Dollar/Japanese Yen',
        yahoo_symbol='USDJPY=X'
    ),
    'USDCNY': DataSource(
        symbol='USDCNY',
        asset_class=AssetClass.FX,
        source='yahoo',
        name='US Dollar/Chinese Yuan',
        yahoo_symbol='USDCNY=X'
    ),
    'GBPUSD': DataSource(
        symbol='GBPUSD',
        asset_class=AssetClass.FX,
        source='yahoo',
        name='British Pound/US Dollar',
        yahoo_symbol='GBPUSD=X'
    ),
    
    # Commodities - Energy
    'WTI': DataSource(
        symbol='WTI',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='WTI Crude Oil',
        yahoo_symbol='CL=F'
    ),
    'BRENT': DataSource(
        symbol='BRENT',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='Brent Crude Oil',
        yahoo_symbol='BZ=F'
    ),
    'NATGAS': DataSource(
        symbol='NATGAS',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='Natural Gas',
        yahoo_symbol='NG=F'
    ),
    
    # Commodities - Industrial Metals
    'COPPER': DataSource(
        symbol='COPPER',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='Copper',
        yahoo_symbol='HG=F'
    ),
    'ALUMINUM': DataSource(
        symbol='ALUMINUM',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='Aluminum',
        yahoo_symbol='ALI=F'
    ),
    
    # Commodities - Agriculture
    'CORN': DataSource(
        symbol='CORN',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='Corn',
        yahoo_symbol='ZC=F'
    ),
    'SOYBEAN': DataSource(
        symbol='SOYBEAN',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='Soybeans',
        yahoo_symbol='ZS=F'
    ),
    'WHEAT': DataSource(
        symbol='WHEAT',
        asset_class=AssetClass.COMMODITY,
        source='yahoo',
        name='Wheat',
        yahoo_symbol='ZW=F'
    ),
    
    # Precious Metals
    'GOLD': DataSource(
        symbol='GOLD',
        asset_class=AssetClass.PRECIOUS_METAL,
        source='yahoo',
        name='Gold',
        yahoo_symbol='GC=F'
    ),
    'SILVER': DataSource(
        symbol='SILVER',
        asset_class=AssetClass.PRECIOUS_METAL,
        source='yahoo',
        name='Silver',
        yahoo_symbol='SI=F'
    ),
    'PLATINUM': DataSource(
        symbol='PLATINUM',
        asset_class=AssetClass.PRECIOUS_METAL,
        source='yahoo',
        name='Platinum',
        yahoo_symbol='PL=F'
    ),
    
    # Cryptocurrencies
    'BTC': DataSource(
        symbol='BTC',
        asset_class=AssetClass.CRYPTO,
        source='coingecko',
        name='Bitcoin',
        coingecko_id='bitcoin'
    ),
    'ETH': DataSource(
        symbol='ETH',
        asset_class=AssetClass.CRYPTO,
        source='coingecko',
        name='Ethereum',
        coingecko_id='ethereum'
    ),
    
    # US Treasuries
    'US2Y': DataSource(
        symbol='US2Y',
        asset_class=AssetClass.BOND,
        source='fred',
        name='US 2-Year Treasury Yield',
        fred_series='DGS2'
    ),
    'US5Y': DataSource(
        symbol='US5Y',
        asset_class=AssetClass.BOND,
        source='fred',
        name='US 5-Year Treasury Yield',
        fred_series='DGS5'
    ),
    'US10Y': DataSource(
        symbol='US10Y',
        asset_class=AssetClass.BOND,
        source='fred',
        name='US 10-Year Treasury Yield',
        fred_series='DGS10'
    ),
    'US30Y': DataSource(
        symbol='US30Y',
        asset_class=AssetClass.BOND,
        source='fred',
        name='US 30-Year Treasury Yield',
        fred_series='DGS30'
    ),
    'TIPS10Y': DataSource(
        symbol='TIPS10Y',
        asset_class=AssetClass.BOND,
        source='fred',
        name='10-Year TIPS Yield',
        fred_series='DFII10'
    ),
    
    # Corporate Bonds
    'IG_OAS': DataSource(
        symbol='IG_OAS',
        asset_class=AssetClass.BOND,
        source='fred',
        name='Investment Grade OAS',
        fred_series='BAMLCC0A0CMTRIV'
    ),
    'HY_OAS': DataSource(
        symbol='HY_OAS',
        asset_class=AssetClass.BOND,
        source='fred',
        name='High Yield OAS',
        fred_series='BAMLH0A0HYM2'
    ),
    
    # Risk Indicators
    'VIX': DataSource(
        symbol='VIX',
        asset_class=AssetClass.EQUITY,
        source='yahoo',
        name='CBOE Volatility Index',
        yahoo_symbol='^VIX'
    ),
    
    # Equity Indices (for reference)
    'SPX': DataSource(
        symbol='SPX',
        asset_class=AssetClass.EQUITY,
        source='yahoo',
        name='S&P 500',
        yahoo_symbol='^GSPC'
    ),
    'NDX': DataSource(
        symbol='NDX',
        asset_class=AssetClass.EQUITY,
        source='yahoo',
        name='NASDAQ 100',
        yahoo_symbol='^NDX'
    ),
}

# Economic indicators to track
ECONOMIC_INDICATORS = {
    'CPI': {
        'name': 'Consumer Price Index',
        'fred_series': 'CPIAUCSL',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'high'
    },
    'CORE_CPI': {
        'name': 'Core CPI',
        'fred_series': 'CPILFESL',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'high'
    },
    'PCE': {
        'name': 'Personal Consumption Expenditures',
        'fred_series': 'PCE',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'high'
    },
    'CORE_PCE': {
        'name': 'Core PCE',
        'fred_series': 'PCEPILFE',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'high'
    },
    'NFP': {
        'name': 'Non-Farm Payrolls',
        'fred_series': 'PAYEMS',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'high'
    },
    'UNEMPLOYMENT': {
        'name': 'Unemployment Rate',
        'fred_series': 'UNRATE',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'high'
    },
    'GDP': {
        'name': 'Gross Domestic Product',
        'fred_series': 'GDP',
        'country': 'US',
        'frequency': 'quarterly',
        'importance': 'high'
    },
    'ISM_MANUFACTURING': {
        'name': 'ISM Manufacturing PMI',
        'fred_series': 'MANEMP',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'medium'
    },
    'ISM_SERVICES': {
        'name': 'ISM Services PMI',
        'fred_series': 'ISMNMI',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'medium'
    },
    'RETAIL_SALES': {
        'name': 'Retail Sales',
        'fred_series': 'RSAFS',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'medium'
    },
    'HOUSING_STARTS': {
        'name': 'Housing Starts',
        'fred_series': 'HOUST',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'medium'
    },
    'INITIAL_CLAIMS': {
        'name': 'Initial Jobless Claims',
        'fred_series': 'ICSA',
        'country': 'US',
        'frequency': 'weekly',
        'importance': 'medium'
    },
    'FED_FUNDS': {
        'name': 'Federal Funds Rate',
        'fred_series': 'FEDFUNDS',
        'country': 'US',
        'frequency': 'monthly',
        'importance': 'high'
    },
    'FED_BALANCE_SHEET': {
        'name': 'Federal Reserve Balance Sheet',
        'fred_series': 'WALCL',
        'country': 'US',
        'frequency': 'weekly',
        'importance': 'high'
    },
}

# ETF flow tickers to monitor
ETF_FLOWS = {
    'SPY': {'name': 'S&P 500 ETF', 'category': 'us_equity'},
    'QQQ': {'name': 'NASDAQ 100 ETF', 'category': 'us_equity'},
    'IWM': {'name': 'Russell 2000 ETF', 'category': 'us_equity'},
    'EEM': {'name': 'Emerging Markets ETF', 'category': 'em_equity'},
    'VWO': {'name': 'FTSE Emerging Markets ETF', 'category': 'em_equity'},
    'TLT': {'name': '20+ Year Treasury ETF', 'category': 'bonds'},
    'IEF': {'name': '7-10 Year Treasury ETF', 'category': 'bonds'},
    'SHY': {'name': '1-3 Year Treasury ETF', 'category': 'bonds'},
    'HYG': {'name': 'High Yield Corporate Bond ETF', 'category': 'bonds'},
    'LQD': {'name': 'Investment Grade Bond ETF', 'category': 'bonds'},
    'GLD': {'name': 'Gold ETF', 'category': 'commodities'},
    'SLV': {'name': 'Silver ETF', 'category': 'commodities'},
    'USO': {'name': 'Oil ETF', 'category': 'commodities'},
    'DBA': {'name': 'Agriculture ETF', 'category': 'commodities'},
    'UUP': {'name': 'Dollar Bullish ETF', 'category': 'fx'},
    'FXE': {'name': 'Euro ETF', 'category': 'fx'},
    'FXY': {'name': 'Japanese Yen ETF', 'category': 'fx'},
}
