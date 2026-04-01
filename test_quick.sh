#!/bin/bash
# Quick start script for testing

# Activate virtual environment
source venv/bin/activate

# Set environment to development mode
export APP_ENV=development
export DEBUG=True

# Run a simple test
echo "Testing data collection..."
python -c "
from src.data_collector.yahoo import YahooFinanceCollector
import asyncio

async def test():
    collector = YahooFinanceCollector()
    df = await collector.collect('EURUSD=X', period='1mo')
    if df is not None:
        print(f'✓ Successfully collected {len(df)} records')
        print(f'Latest close: {df.iloc[-1][\"close\"]:.4f}')
    else:
        print('✗ Failed to collect data')

asyncio.run(test())
"

echo ""
echo "Testing FRED collection (requires API key)..."
python -c "
from src.data_collector.fred import FREDCollector
import asyncio

async def test():
    collector = FREDCollector()
    if collector.fred is None:
        print('⚠ FRED API key not configured, skipping test')
        return
    
    df = await collector.collect('DGS10')
    if df is not None:
        print(f'✓ Successfully collected {len(df)} records')
        print(f'Latest 10Y yield: {df.iloc[-1][\"value\"]:.2f}%')
    else:
        print('✗ Failed to collect data')

asyncio.run(test())
"

echo ""
echo "Testing analysis engine..."
python -c "
from src.analysis_engine.analyzer import MacroAnalyzer

analyzer = MacroAnalyzer()
print('✓ Analysis engine initialized successfully')
"

echo ""
echo "All tests completed!"
