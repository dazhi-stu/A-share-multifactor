"""
绩效评估模块
计算年化收益率、年化波动率、夏普比率、最大回撤等指标
"""

import pandas as pd
import numpy as np


def annual_return(value_series):
    """计算年化收益率"""
    total_ret = value_series.iloc[-1] / value_series.iloc[0] - 1
    years = len(value_series) / 252
    return (1 + total_ret) ** (1/years) - 1


def annual_volatility(returns_series):
    """计算年化波动率"""
    return returns_series.std() * np.sqrt(252)


def sharpe_ratio(value_series, risk_free_rate=0):
    """计算夏普比率"""
    ret = value_series.pct_change().dropna()
    ann_ret = annual_return(value_series)
    ann_vol = annual_volatility(ret)
    if ann_vol == 0:
        return 0
    return (ann_ret - risk_free_rate) / ann_vol


def max_drawdown(value_series):
    """计算最大回撤"""
    cummax = value_series.cummax()
    drawdown = (value_series - cummax) / cummax
    return drawdown.min()


def performance_summary(portfolio_value, benchmark):
    """
    生成绩效汇总表
    参数:
        portfolio_value: 策略净值序列
        benchmark: 基准价格序列
    返回:
        DataFrame 汇总表
    """
    port_ret = portfolio_value.pct_change().dropna()
    bench_ret = benchmark.pct_change().dropna()
    
    summary = pd.DataFrame({
        '年化收益率': [annual_return(portfolio_value), annual_return(benchmark)],
        '年化波动率': [annual_volatility(port_ret), annual_volatility(bench_ret)],
        '夏普比率': [sharpe_ratio(portfolio_value), sharpe_ratio(benchmark)],
        '最大回撤': [max_drawdown(portfolio_value), max_drawdown(benchmark)]
    }, index=['策略', '基准'])
    
    return summary