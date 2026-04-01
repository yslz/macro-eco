"""
Report Generator - Creates daily macro analysis reports
"""
from jinja2 import Template
from datetime import datetime
from typing import Dict, List
import pandas as pd
from pathlib import Path
from loguru import logger
from config.settings import settings


class ReportGenerator:
    """
    Generates daily macro analysis reports in multiple formats
    """
    
    def __init__(self, output_dir: str = None):
        self.output_dir = Path(output_dir or settings.REPORT_OUTPUT_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_html_report(
        self,
        analysis: Dict,
        market_data: Dict[str, pd.DataFrame],
        recommendations: List[Dict]
    ) -> str:
        """
        Generate HTML report
        
        Returns:
            Path to generated HTML file
        """
        # Prepare market summary with proper formatting
        market_html = self._generate_market_html(market_data)
        
        # Translate recommendations
        translated_recs = []
        asset_map = {'Equity': '股票', 'Bonds': '债券', 'Commodities': '商品', 'Cash': '现金'}
        action_map = {'overweight': '超配', 'neutral': '标配', 'underweight': '低配'}
        rationale_map = {
            'Balanced equity exposure with sector rotation': '均衡股票配置，行业轮动',
            'Maintain core bond allocation with barbell strategy': '维持核心债券配置，哑铃策略',
            'Balanced commodity exposure': '均衡商品配置',
            'Minimize cash drag in favorable risk environment': '在有利风险环境下最小化现金拖累'
        }
        
        for rec in recommendations:
            asset_cn = asset_map.get(rec['asset_class'], rec['asset_class'])
            action_cn = action_map.get(rec['action'], rec['action'])
            rationale_cn = rationale_map.get(rec['rationale'], rec['rationale'])
            translated_recs.append({
                'asset_class': asset_cn,
                'action': action_cn,
                'weight': rec['weight'],
                'rationale': rationale_cn
            })
        
        template = Template(self._get_complete_html_template())
        
        report_data = {
            'report_date': datetime.now().strftime('%Y年%m月%d日'),
            'analysis': analysis,
            'market_html': market_html,
            'recommendations': translated_recs,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        html_content = template.render(report_data)
        
        # Save to file
        filename = f"macro_daily_{datetime.now().strftime('%Y%m%d')}.html"
        filepath = self.output_dir / filename
        filepath.write_text(html_content, encoding='utf-8')
        
        logger.info(f"HTML report saved to {filepath}")
        return str(filepath)
    
    def _generate_market_html(self, market_data: Dict[str, pd.DataFrame]) -> str:
        """Generate HTML tables for market data"""
        html = []
        
        # Equity table
        equity_symbols = ['SPY', 'QQQ', 'IWM', 'DIA', 'EEM']
        equity_names = {'SPY': '标普 500', 'QQQ': '纳斯达克 100', 'IWM': '罗素 2000', 'DIA': '道琼斯', 'EEM': '新兴市场'}
        
        html.append("<h3>📈 股市表现</h3>")
        html.append("<table><tr><th>标的</th><th>名称</th><th>价格</th><th>日变化</th></tr>")
        for symbol in equity_symbols:
            if symbol in market_data and not market_data[symbol].empty:
                df = market_data[symbol]
                latest = df.iloc[-1]['close']
                if len(df) > 1:
                    prev = df.iloc[-2]['close']
                    change = ((latest - prev) / prev) * 100
                else:
                    change = 0
                name = equity_names.get(symbol, symbol)
                change_class = "positive" if change >= 0 else "negative"
                html.append(f"<tr><td>{symbol}</td><td>{name}</td><td>${latest:.2f}</td><td class='{change_class}'>{change:+.2f}%</td></tr>")
        html.append("</table>")
        
        # Bond table
        bond_symbols = ['TLT', 'IEF', 'HYG', 'LQD']
        bond_names = {'TLT': '20 年期 + 国债', 'IEF': '7-10 年期国债', 'HYG': '高收益债', 'LQD': '投资级债'}
        
        html.append("<h3>📉 债券市场</h3>")
        html.append("<table><tr><th>标的</th><th>名称</th><th>价格</th><th>日变化</th></tr>")
        for symbol in bond_symbols:
            if symbol in market_data and not market_data[symbol].empty:
                df = market_data[symbol]
                latest = df.iloc[-1]['close']
                if len(df) > 1:
                    prev = df.iloc[-2]['close']
                    change = ((latest - prev) / prev) * 100
                else:
                    change = 0
                name = bond_names.get(symbol, symbol)
                change_class = "positive" if change >= 0 else "negative"
                html.append(f"<tr><td>{symbol}</td><td>{name}</td><td>${latest:.2f}</td><td class='{change_class}'>{change:+.2f}%</td></tr>")
        html.append("</table>")
        
        # Commodities table
        html.append("<h3>🏆 大宗商品</h3>")
        html.append("<table><tr><th>品种</th><th>价格</th></tr>")
        
        if 'GLD' in market_data and not market_data['GLD'].empty:
            gold = market_data['GLD'].iloc[-1]['close']
            html.append(f"<tr><td>黄金 (GLD)</td><td>${gold:.2f}</td></tr>")
        
        if 'SLV' in market_data and not market_data['SLV'].empty:
            silver = market_data['SLV'].iloc[-1]['close']
            html.append(f"<tr><td>白银 (SLV)</td><td>${silver:.2f}</td></tr>")
            html.append(f"<tr><td>金银比</td><td>{gold/silver:.2f}</td></tr>")
        
        if 'USO' in market_data and not market_data['USO'].empty:
            oil = market_data['USO'].iloc[-1]['close']
            html.append(f"<tr><td>原油 (USO)</td><td>${oil:.2f}</td></tr>")
        html.append("</table>")
        
        return "\n".join(html)
    
    def generate_markdown_report(
        self,
        analysis: Dict,
        market_data: Dict[str, pd.DataFrame],
        recommendations: List[Dict]
    ) -> str:
        """
        Generate Markdown report
        
        Returns:
            Path to generated MD file
        """
        md_content = self._build_markdown_report(analysis, market_data, recommendations)
        
        filename = f"macro_daily_{datetime.now().strftime('%Y%m%d')}.md"
        filepath = self.output_dir / filename
        filepath.write_text(md_content, encoding='utf-8')
        
        logger.info(f"Markdown report saved to {filepath}")
        return str(filepath)
    
    def _prepare_market_summary(self, market_data: Dict[str, pd.DataFrame]) -> Dict:
        """Prepare market summary statistics"""
        summary = {}
        
        for asset_class in ['fx', 'commodity', 'precious_metal', 'crypto', 'bond']:
            summary[asset_class] = []
            
            for symbol, df in market_data.items():
                if df.empty:
                    continue
                
                latest = df.iloc[-1]
                if len(df) > 1:
                    prev = df.iloc[-2]
                    change_pct = ((latest['close'] - prev['close']) / prev['close'] * 100) if 'close' in latest else 0
                else:
                    change_pct = 0
                
                summary[asset_class].append({
                    'symbol': symbol,
                    'price': round(latest['close'], 2) if 'close' in latest else 0,
                    'change_pct': round(change_pct, 2)
                })
        
        return summary
    
    def _build_markdown_report(
        self,
        analysis: Dict,
        market_data: Dict[str, pd.DataFrame],
        recommendations: List[Dict]
    ) -> str:
        """Build markdown report content"""
        md = f"""# 全球宏观经济与资本流向日报
# Global Macro & Capital Flow Daily

**报告日期**: {analysis.get('analysis_date', 'N/A')}  
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 【执行摘要 Executive Summary】

### 市场状态
- **市场体制**: {analysis.get('market_regime', 'N/A')}
- **流动性指数**: {analysis.get('liquidity_score', 'N/A')}/100
- **风险情绪**: {analysis.get('risk_sentiment', 'N/A')}/100
- **美元趋势**: {analysis.get('dollar_trend', 'N/A')}
- **资本流向**: {analysis.get('dollar_flow_direction', 'N/A')}

### 核心观点
{self._format_drivers(analysis.get('key_drivers', []))}

### 置信度
分析置信度：{analysis.get('confidence_level', 'N/A')}%

---

## 【市场概览 Market Overview】

### 外汇市场
{self._format_market_table(market_data, ['DXY', 'EURUSD', 'USDJPY', 'USDCNY'])}

### 大宗商品
{self._format_market_table(market_data, ['WTI', 'BRENT', 'COPPER'])}

### 贵金属
{self._format_market_table(market_data, ['GOLD', 'SILVER'])}

### 债券市场
{self._format_bond_table(market_data)}

### 加密货币
{self._format_market_table(market_data, ['BTC', 'ETH'])}

---

## 【流动性分析 Liquidity Analysis】

### 流动性指数构成
{self._format_components(analysis.get('liquidity_components', {}))}

**解读**: 
- >70: 流动性宽松 → 利好风险资产
- 50-70: 中性
- <50: 流动性紧张 → 防御为主

---

## 【风险情绪分析 Risk Sentiment】

### 风险情绪指数构成
{self._format_components(analysis.get('risk_components', {}))}

**解读**:
- >70: Risk-On → 股票↑ 商品↑ 高收益债↑
- 40-70: Neutral → 均衡配置
- <40: Risk-Off → 债券↑ 黄金↑ 美元↑

---

## 【投资建议 Investment Recommendations】

{self._format_recommendations(recommendations)}

---

## 【风险提示 Risk Alert】

⚠️ 本报告仅供参考，不构成投资建议。市场有风险，投资需谨慎。

---

*报告由 Global Macro Analysis System 自动生成*
"""
        return md
    
    def _format_market_table(
        self,
        market_data: Dict[str, pd.DataFrame],
        symbols: List[str]
    ) -> str:
        """Format market data as markdown table"""
        if not market_data:
            return "数据暂不可用"
        
        lines = ["| 标的 | 价格 | 日变化 |", "|------|------|--------|"]
        
        for symbol in symbols:
            for sym, df in market_data.items():
                if symbol in sym and not df.empty:
                    latest = df.iloc[-1]
                    price = latest['close'] if 'close' in latest else 0
                    
                    if len(df) > 1:
                        change = ((latest['close'] - df.iloc[-2]['close']) / df.iloc[-2]['close'] * 100)
                        change_str = f"{change:+.2f}%"
                    else:
                        change_str = "N/A"
                    
                    lines.append(f"| {symbol} | {price:.2f} | {change_str} |")
                    break
        
        return "\n".join(lines)
    
    def _format_bond_table(self, market_data: Dict[str, pd.DataFrame]) -> str:
        """Format bond yields as markdown table"""
        lines = ["| 指标 | 收益率 | 日变化 |", "|------|--------|--------|"]
        
        bond_symbols = ['US2Y', 'US5Y', 'US10Y', 'US30Y']
        for symbol in bond_symbols:
            for sym, df in market_data.items():
                if symbol in sym and not df.empty:
                    latest = df.iloc[-1]
                    yield_val = latest['value'] if 'value' in latest else latest.get('close', 0)
                    
                    if len(df) > 1:
                        prev = df.iloc[-2]
                        change = (latest['value'] - prev['value']) * 100 if 'value' in latest else 0
                        change_str = f"{change:+.1f}bp"
                    else:
                        change_str = "N/A"
                    
                    lines.append(f"| {symbol} | {yield_val:.2f}% | {change_str} |")
                    break
        
        return "\n".join(lines)
    
    def _format_drivers(self, drivers: List[str]) -> str:
        """Format key drivers as bullet points"""
        if not drivers:
            return "暂无明确驱动因素"
        
        return "\n".join([f"• {driver}" for driver in drivers])
    
    def _format_components(self, components: Dict) -> str:
        """Format component scores"""
        if not components:
            return "数据暂不可用"
        
        lines = []
        for name, score in components.items():
            lines.append(f"- {name}: {score:.1f}")
        return "\n".join(lines)
    
    def _format_recommendations(self, recommendations: List[Dict]) -> str:
        """Format investment recommendations"""
        if not recommendations:
            return "暂无具体建议"
        
        # Translation mappings
        action_map = {
            'overweight': '超配',
            'neutral': '标配',
            'underweight': '低配'
        }
        
        asset_map = {
            'Equity': '股票',
            'Bonds': '债券',
            'Commodities': '商品',
            'Cash': '现金',
            'Crypto': '加密货币',
            'Emerging Markets': '新兴市场'
        }
        
        rationale_map = {
            'Balanced equity exposure with sector rotation': '均衡股票配置，行业轮动',
            'Maintain core bond allocation with barbell strategy': '维持核心债券配置，哑铃策略',
            'Balanced commodity exposure': '均衡商品配置',
            'Minimize cash drag in favorable risk environment': '在有利风险环境下最小化现金拖累',
            'Risk-on environment favors equities, especially cyclicals and EM': '风险偏好环境利好股票，尤其是周期股和新兴市场',
            'Defensive positioning with focus on quality and low volatility': '防御性配置，聚焦质量和低波动',
            'Flight to quality and duration in risk-off environment': '避险环境下追求质量和久期',
            'Reduce duration exposure in risk-on environment': '风险偏好环境下降低久期风险',
            'Strong growth expectations and loose liquidity support commodities': '强增长预期和宽松流动性支撑商品',
            'Selective commodity exposure, prefer gold as hedge': '选择性商品配置，偏好黄金对冲',
            'Maintain elevated cash for defensive positioning and dry powder': '维持高现金仓位以防御和保留弹药'
        }
        
        lines = ["| 资产类别 | 建议 | 权重 | 逻辑 |", "|----------|------|------|------|"]
        
        for rec in recommendations:
            asset_class = asset_map.get(rec.get('asset_class', ''), rec.get('asset_class', 'N/A'))
            action = action_map.get(rec.get('action', ''), rec.get('action', 'N/A'))
            weight = rec.get('weight', 'N/A')
            rationale = rec.get('rationale', 'N/A')
            
            # Translate rationale if we have a translation, otherwise use original
            for key, value in rationale_map.items():
                if key in rationale:
                    rationale = value
                    break
            
            lines.append(
                f"| {asset_class} | {action} | {weight}% | {rationale} |"
            )
        
        return "\n".join(lines)
    
    def _get_complete_html_template(self) -> str:
        """Get complete HTML template for report"""
        return """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>全球宏观经济日报 - {{ report_date }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
        h1 { color: #2c3e50; }
        h2 { color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 10px; margin-top: 30px; }
        h3 { color: #7f8c8d; margin-top: 20px; }
        .summary { background: #ecf0f1; padding: 20px; border-radius: 5px; margin: 20px 0; }
        .metric { display: inline-block; margin: 10px 20px; }
        .metric-value { font-size: 24px; font-weight: bold; color: #2980b9; }
        table { border-collapse: collapse; width: 100%; margin: 20px 0; }
        th, td { border: 1px solid #bdc3c7; padding: 10px; text-align: left; }
        th { background: #3498db; color: white; }
        tr:nth-child(even) { background: #f8f9fa; }
        .positive { color: #27ae60; font-weight: bold; }
        .negative { color: #e74c3c; font-weight: bold; }
        .rec-table { background: #fff; }
        .rec-table th { background: #2c3e50; }
    </style>
</head>
<body>
    <h1>📊 全球宏观经济与资本流向日报</h1>
    <p><strong>报告日期</strong>: {{ report_date }}</p>
    
    <div class="summary">
        <h2>📋 执行摘要</h2>
        <div class="metric">
            <div>市场体制</div>
            <div class="metric-value">{{ analysis.market_regime }}</div>
        </div>
        <div class="metric">
            <div>流动性指数</div>
            <div class="metric-value">{{ analysis.liquidity_score }}<span style="font-size:16px">/100</span></div>
        </div>
        <div class="metric">
            <div>风险情绪</div>
            <div class="metric-value">{{ analysis.risk_sentiment }}<span style="font-size:16px">/100</span></div>
        </div>
        <div class="metric">
            <div>美元趋势</div>
            <div class="metric-value">{{ analysis.dollar_trend }}</div>
        </div>
        <div class="metric">
            <div>资本流向</div>
            <div class="metric-value">{{ analysis.dollar_flow_direction }}</div>
        </div>
        <div class="metric">
            <div>置信度</div>
            <div class="metric-value">{{ analysis.confidence_level }}<span style="font-size:16px">%</span></div>
        </div>
    </div>
    
    <h2>📈 市场概览</h2>
    {{ market_html | safe }}
    
    <h2>💡 投资建议</h2>
    <table class="rec-table">
        <tr>
            <th>资产类别</th>
            <th>建议</th>
            <th>权重</th>
            <th>逻辑</th>
        </tr>
        {% for rec in recommendations %}
        <tr>
            <td><strong>{{ rec.asset_class }}</strong></td>
            <td>{{ rec.action }}</td>
            <td>{{ rec.weight }}%</td>
            <td>{{ rec.rationale }}</td>
        </tr>
        {% endfor %}
    </table>
    
    <h2>⚠️ 风险提示</h2>
    <p>本报告仅供参考，不构成投资建议。市场有风险，投资需谨慎。</p>
    
    <p><small style="color: #95a5a6;">生成时间：{{ generated_at }} | Global Macro Analysis System</small></p>
</body>
</html>
"""
