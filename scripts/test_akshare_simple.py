#!/usr/bin/env python
"""
AKShare 简单测试
"""
import sys
sys.path.insert(0, '.')

# 清除代理
import os
for key in list(os.environ.keys()):
    if 'proxy' in key.lower():
        del os.environ[key]

import akshare as ak
import time

print("="*60)
print("AKShare 测试")
print("="*60)

# 测试 3 次，避免网络波动
for attempt in range(3):
    print(f"\n尝试 {attempt + 1}/3...")
    try:
        df = ak.fund_etf_hist_em(symbol='510300', period='daily', adjust='qfq')
        print(f"✓ 成功：{len(df)} 条记录")
        print(f"  最新收盘价：¥{df.iloc[-1]['收盘']:.2f}")
        print(f"  日期范围：{df.iloc[0]['日期']} 至 {df.iloc[-1]['日期']}")
        break
    except Exception as e:
        print(f"  失败：{str(e)[:80]}...")
        if attempt < 2:
            print("  等待 3 秒后重试...")
            time.sleep(3)
else:
    print("\n✗ 所有尝试失败")

print("\n测试完成")
