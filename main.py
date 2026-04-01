"""
Global Macro Analysis System - Main Entry Point
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict
from loguru import logger

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import settings
from src.data_collector.coordinator import DataCollectionCoordinator
from src.analysis_engine.analyzer import MacroAnalyzer
from src.report_generator.generator import ReportGenerator


def setup_logging():
    """Configure logging"""
    logger.remove()
    logger.add(
        settings.LOG_FILE,
        level=settings.LOG_LEVEL,
        rotation="100 MB",
        retention="30 days"
    )
    logger.add(
        sys.stdout,
        level=settings.LOG_LEVEL,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>"
    )


async def run_daily_analysis():
    """
    Run complete daily analysis pipeline
    """
    setup_logging()
    logger.info("=" * 60)
    logger.info("Starting Daily Macro Analysis Pipeline")
    logger.info("=" * 60)
    
    start_time = datetime.now()
    
    try:
        # Step 1: Data Collection
        logger.info("Step 1: Collecting market data...")
        coordinator = DataCollectionCoordinator()
        
        try:
            data = await coordinator.collect_daily_data()
            await coordinator.save_to_database(data)
            logger.info(f"✓ Data collection complete: {len(data['market_data'])} assets")
        finally:
            await coordinator.close()
        
        # Step 2: Macro Analysis
        logger.info("Step 2: Running macro analysis...")
        analyzer = MacroAnalyzer()
        
        analysis = analyzer.generate_daily_analysis(
            market_data=data['market_data'],
            economic_data=data['economic_data'],
            derived_metrics=data['derived_metrics']
        )
        logger.info(f"✓ Analysis complete. Regime: {analysis['market_regime']}")
        
        # Step 3: Generate Recommendations
        logger.info("Step 3: Generating investment recommendations...")
        recommendations = generate_recommendations(analysis)
        
        # Step 4: Generate Reports
        logger.info("Step 4: Generating reports...")
        report_gen = ReportGenerator()
        
        html_path = report_gen.generate_html_report(
            analysis=analysis,
            market_data=data['market_data'],
            recommendations=recommendations
        )
        logger.info(f"✓ HTML report: {html_path}")
        
        md_path = report_gen.generate_markdown_report(
            analysis=analysis,
            market_data=data['market_data'],
            recommendations=recommendations
        )
        logger.info(f"✓ Markdown report: {md_path}")
        
        # Summary
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info("=" * 60)
        logger.info(f"✓ Daily analysis complete in {elapsed:.2f}s")
        logger.info(f"Market Regime: {analysis['market_regime']}")
        logger.info(f"Liquidity Score: {analysis['liquidity_score']}/100")
        logger.info(f"Risk Sentiment: {analysis['risk_sentiment']}/100")
        logger.info(f"Dollar Trend: {analysis['dollar_trend']}")
        logger.info("=" * 60)
        
        return {
            'success': True,
            'analysis': analysis,
            'reports': {
                'html': html_path,
                'markdown': md_path
            }
        }
        
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        return {
            'success': False,
            'error': str(e)
        }


def generate_recommendations(analysis: Dict) -> list:
    """
    Generate asset allocation recommendations based on analysis
    
    Returns:
        List of recommendation dictionaries
    """
    regime = analysis.get('market_regime', 'neutral')
    liquidity = analysis.get('liquidity_score', 50)
    risk = analysis.get('risk_sentiment', 50)
    
    # Base allocations by regime
    if regime == 'risk_on':
        base_allocation = {
            'equity': 50,
            'bonds': 20,
            'commodities': 20,
            'cash': 10
        }
    elif regime == 'risk_off':
        base_allocation = {
            'equity': 25,
            'bonds': 45,
            'commodities': 10,
            'cash': 20
        }
    else:  # neutral
        base_allocation = {
            'equity': 40,
            'bonds': 35,
            'commodities': 15,
            'cash': 10
        }
    
    recommendations = []
    
    # Equity recommendation
    if regime == 'risk_on':
        equity_action = 'overweight'
        equity_rationale = 'Risk-on environment favors equities, especially cyclicals and EM'
    elif regime == 'risk_off':
        equity_action = 'underweight'
        equity_rationale = 'Defensive positioning with focus on quality and low volatility'
    else:
        equity_action = 'neutral'
        equity_rationale = 'Balanced equity exposure with sector rotation'
    
    recommendations.append({
        'asset_class': 'Equity',
        'action': equity_action,
        'weight': base_allocation['equity'],
        'rationale': equity_rationale
    })
    
    # Bonds recommendation
    if regime == 'risk_off' or liquidity < 50:
        bonds_action = 'overweight'
        bonds_rationale = 'Flight to quality and duration in risk-off environment'
    elif regime == 'risk_on':
        bonds_action = 'underweight'
        bonds_rationale = 'Reduce duration exposure in risk-on environment'
    else:
        bonds_action = 'neutral'
        bonds_rationale = 'Maintain core bond allocation with barbell strategy'
    
    recommendations.append({
        'asset_class': 'Bonds',
        'action': bonds_action,
        'weight': base_allocation['bonds'],
        'rationale': bonds_rationale
    })
    
    # Commodities recommendation
    if liquidity > 70 and risk > 60:
        comm_action = 'overweight'
        comm_rationale = 'Strong growth expectations and loose liquidity support commodities'
    elif regime == 'risk_off':
        comm_action = 'neutral'
        comm_rationale = 'Selective commodity exposure, prefer gold as hedge'
    else:
        comm_action = 'neutral'
        comm_rationale = 'Balanced commodity exposure'
    
    recommendations.append({
        'asset_class': 'Commodities',
        'action': comm_action,
        'weight': base_allocation['commodities'],
        'rationale': comm_rationale
    })
    
    # Cash recommendation
    if regime == 'risk_off' or liquidity < 40:
        cash_action = 'overweight'
        cash_rationale = 'Maintain elevated cash for defensive positioning and dry powder'
    else:
        cash_action = 'underweight'
        cash_rationale = 'Minimize cash drag in favorable risk environment'
    
    recommendations.append({
        'asset_class': 'Cash',
        'action': cash_action,
        'weight': base_allocation['cash'],
        'rationale': cash_rationale
    })
    
    return recommendations


if __name__ == "__main__":
    result = asyncio.run(run_daily_analysis())
    
    if result['success']:
        print("\n✅ Daily analysis completed successfully!")
        print(f"\nReports saved to:")
        print(f"  HTML: {result['reports']['html']}")
        print(f"  Markdown: {result['reports']['markdown']}")
    else:
        print(f"\n❌ Analysis failed: {result['error']}")
        sys.exit(1)
