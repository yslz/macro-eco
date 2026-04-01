# ETF 预测系统 - SESSION 保存

**保存时间**: 2026-04-01 15:00
**阶段**: Phase 3 完成 (等待网络恢复)

---

## 📊 项目状态

### ✅ 已完成的工作

**Phase 1 - 基础框架**:
- ✅ ETF 配置 (26 个 ETF)
- ✅ OPENCODE 客户端 (TUI 调用)
- ✅ 数据加载器框架
- ✅ 特征工程框架

**Phase 2 - 预测模型**:
- ✅ XGBoost 模型 (已安装)
- ✅ 概率校准器
- ✅ AKShare 数据加载器
- ✅ 完整预测流程脚本

**Phase 3 - OPENCODE 集成**:
- ✅ 预测结果解读
- ✅ 投资报告生成
- ✅ 智能问答功能

### ⚠️ 待解决问题

**网络问题**:
- AKShare 连接不稳定
- 需要关闭代理运行
- 建议使用本地数据测试

---

## 📁 项目结构

```
macro-eco/
├── config/
│   ├── settings.py           # 系统配置
│   └── etf_config.py         # ETF 配置 (26 个)
├── src/etf_predictor/
│   ├── data/
│   │   ├── etf_data_loader.py
│   │   ├── akshare_loader.py    # AKShare 加载器
│   │   └── feature_engineer.py  # 特征工程
│   ├── models/
│   │   └── xgboost_model.py     # XGBoost 预测模型
│   ├── probability/
│   │   └── probability_calibration.py
│   └── opencode/
│       └── client.py            # OPENCODE 客户端
├── scripts/
│   ├── run_full_prediction.py   # 完整预测流程
│   ├── test_akshare_simple.py   # AKShare 测试
│   └── test_phase2_simple.py    # 简化测试
└── docs/
    ├── PHASE2_IMPLEMENTATION.md
    └── PHASE3_SUMMARY.md
```

---

## 🔧 环境配置

### Python 环境
```bash
source venv/bin/activate
```

### 已安装的关键依赖
- xgboost==3.2.0
- scikit-learn==1.4.2
- akshare (最新版)
- pandas==2.2.2
- numpy==1.26.4

### API Keys (已配置)
- Alpha Vantage: YKPH0QAWLW7RIDPM
- FRED: 65e6469ba6a70fcf3bc9160653476de1

---

## 🚀 重启后恢复步骤

### 1. 激活环境
```bash
cd /home/yslz/code/macro-eco
source venv/bin/activate
```

### 2. 关闭代理 (使用 AKShare 必需)
```bash
unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy
```

### 3. 测试 AKShare
```bash
python scripts/test_akshare_simple.py
```

### 4. 运行完整预测
```bash
python scripts/run_full_prediction.py
```

---

## 📝 配置说明

### ETF 列表 (26 个)

**A 股 ETF (10 个)**:
- 510300 - 沪深 300ETF
- 510500 - 中证 500ETF
- 518880 - 黄金 ETF
- 513500 - 标普 500ETF
- 513100 - 纳指 ETF
- 等...

**美股 ETF (16 个)**:
- SPY - 标普 500 ETF
- QQQ - 纳斯达克 100 ETF
- XLK - 科技 ETF
- XLF - 金融 ETF
- 等...

### 预测配置
- 预测周期：30 天 + 90 天
- 回测范围：10 年
- 特征数量：40+

---

## 🎯 下一步计划

### 立即可做
1. 重启电脑
2. 关闭代理
3. 测试 AKShare 连接
4. 运行完整预测

### 如果网络仍不稳定
1. 创建本地 CSV 测试数据
2. 先验证流程
3. 等待网络恢复

---

## 💡 常见问题

### Q: AKShare 连接失败
**A**: 
```bash
# 1. 确保关闭代理
unset HTTP_PROXY HTTPS_PROXY

# 2. 多试几次 (网络波动)
python scripts/test_akshare_simple.py

# 3. 或使用本地数据
```

### Q: XGBoost 未找到
**A**: 
```bash
pip install xgboost -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q: OPENCODE 调用失败
**A**: 
```bash
# 检查 OPENCODE 是否可用
opencode run "测试"
```

---

## 📞 联系信息

**项目位置**: /home/yslz/code/macro-eco
**文档位置**: docs/PHASE3_SUMMARY.md
**配置位置**: config/etf_config.py

---

**祝重启顺利！网络恢复后即可运行完整预测！** 🎉

