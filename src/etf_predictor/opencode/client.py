"""
OPENCODE TUI 客户端封装
用于调用 OPENCODE 的 AI 能力
"""
import subprocess
import json
from typing import Optional
from loguru import logger


class OpenCodeClient:
    """OPENCODE TUI 客户端"""
    
    def __init__(self, timeout: int = 120):
        """
        初始化 OPENCODE 客户端
        
        Args:
            timeout: 调用超时时间 (秒)
        """
        self.timeout = timeout
    
    def chat(self, prompt: str) -> str:
        """
        与 OPENCODE 对话
        
        Args:
            prompt: 输入的问题/指令
            
        Returns:
            OPENCODE 的文字回复
        """
        try:
            logger.debug(f"调用 OPENCODE: {prompt[:100]}...")
            
            # 调用 OPENCODE run 命令
            result = subprocess.run(
                ['opencode', 'run', prompt],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode == 0:
                response = result.stdout.strip()
                logger.info(f"OPENCODE 回复长度：{len(response)} 字符")
                return response
            else:
                error_msg = result.stderr.strip() or f"返回码：{result.returncode}"
                logger.warning(f"OPENCODE 调用失败：{error_msg}")
                return f"OPENCODE 调用失败：{error_msg}"
                
        except subprocess.TimeoutExpired:
            logger.error(f"OPENCODE 调用超时 ({self.timeout}秒)")
            return "OPENCODE 调用超时，请重试"
        except FileNotFoundError:
            logger.error("未找到 opencode 命令，请确认已安装并配置好 OPENCODE")
            return "错误：未找到 opencode 命令"
        except Exception as e:
            logger.error(f"OPENCODE 调用异常：{str(e)}")
            return f"OPENCODE 调用异常：{str(e)}"
    
    def interpret_prediction(self, symbol: str, prediction_data: dict, 
                           market_context: dict) -> str:
        """
        让 OPENCODE 解读 ETF 预测结果
        
        Args:
            symbol: ETF 代码
            prediction_data: 预测数据
            market_context: 市场环境数据
            
        Returns:
            OPENCODE 生成的解读文字
        """
        prompt = f"""你是一位资深 ETF 分析师，拥有 20 年华尔街经验。请解读以下 ETF 预测:

【标的信息】
代码：{symbol}
当前价格：${market_context.get('current_price', 'N/A')}

【30 天预测】
  - 上涨概率：{prediction_data.get('prob_up_30d', 'N/A')}%
  - 下跌概率：{prediction_data.get('prob_down_30d', 'N/A')}%
  - 期望回报：{prediction_data.get('expected_return_30d', 'N/A')}%

【90 天预测】
  - 上涨概率：{prediction_data.get('prob_up_90d', 'N/A')}%
  - 下跌概率：{prediction_data.get('prob_down_90d', 'N/A')}%
  - 期望回报：{prediction_data.get('expected_return_90d', 'N/A')}%

【市场环境】
  - 10Y 美债收益率：{market_context.get('treasury_10y', 'N/A')}%
  - VIX 指数：{market_context.get('vix', 'N/A')}
  - 标普 500: ${market_context.get('spy_price', 'N/A')}

请用专业但易懂的中文解读:
1. 这个预测意味着什么？(100 字)
2. 主要驱动因素是什么？(100 字)
3. 投资者应该如何操作？(100 字)
4. 主要风险是什么？(50 字)

总计 350-400 字。要求客观、专业、有洞察力。"""

        return self.chat(prompt)
    
    def generate_daily_report(self, all_predictions: dict, 
                            market_summary: str) -> str:
        """
        让 OPENCODE 生成每日投资报告
        
        Args:
            all_predictions: 所有 ETF 的预测结果
            market_summary: 市场概览
            
        Returns:
            OPENCODE 生成的完整报告
        """
        prompt = f"""你是一位首席投资官 (CIO)。请撰写一份行业 ETF 每日投资分析报告。

【市场概览】
{market_summary}

【ETF 预测汇总】
{json.dumps(all_predictions, indent=2, ensure_ascii=False)}

报告结构:
1. 执行摘要 (200 字) - 核心观点和市场判断
2. 市场展望 (300 字) - 宏观环境和驱动因素
3. 行业配置建议 (每个行业 50 字) - 超配/标配/低配建议
4. 风险提示 (150 字) - 主要风险和应对策略

要求:
- 专业、客观、有数据支持
- 避免模糊表述，给出明确观点
- 使用中文，总字数 1000-1200 字"""

        return self.chat(prompt)
    
    def answer_question(self, question: str, context: dict = None) -> str:
        """
        让 OPENCODE 回答投资相关问题
        
        Args:
            question: 用户问题
            context: 可选的背景数据
            
        Returns:
            OPENCODE 的回答
        """
        if context:
            prompt = f"""基于以下背景数据回答问题:

【背景数据】
{json.dumps(context, indent=2, ensure_ascii=False)}

【用户问题】
{question}

请用专业、准确的语言回答，提供数据支持。"""
        else:
            prompt = question
        
        return self.chat(prompt)


# 全局客户端实例
_opencode_client = None


def get_opencode_client() -> OpenCodeClient:
    """获取 OPENCODE 客户端单例"""
    global _opencode_client
    if _opencode_client is None:
        _opencode_client = OpenCodeClient()
    return _opencode_client
