"""
因子计算与预处理模块
包含因子计算、去极值、标准化、行业中性化等功能
"""

import pandas as pd
import numpy as np


def calculate_returns(prices):
    """计算日收益率（保留NaN）"""
    return prices.pct_change()


def calculate_ep(pe):
    """计算EP因子 = 1/市盈率"""
    ep = 1.0 / pe
    ep.replace([np.inf, -np.inf], np.nan, inplace=True)
    return ep


def calculate_bp(pb):
    """计算BP因子 = 1/市净率"""
    bp = 1.0 / pb
    bp.replace([np.inf, -np.inf], np.nan, inplace=True)
    return bp


def calculate_momentum(prices, window=20):
    """计算动量因子 = 过去N日累计收益率"""
    return prices.pct_change(window)


def calculate_volatility(returns, window=20):
    """计算波动率因子 = 过去N日收益率标准差"""
    return returns.rolling(window).std()


def process_factor(factor_df):
    """
    因子预处理：MAD法去极值 + 截面标准化
    参数:
        factor_df: DataFrame, index=日期, columns=股票
    返回:
        处理后的因子 DataFrame
    """
    processed = factor_df.copy()
    
    # MAD去极值
    for date in processed.index:
        row = processed.loc[date].dropna()
        if len(row) < 10:
            continue
        median = row.median()
        mad = (row - median).abs().median()
        upper = median + 3 * 1.4826 * mad
        lower = median - 3 * 1.4826 * mad
        processed.loc[date] = processed.loc[date].clip(lower, upper)
    
    # 标准化
    row_mean = processed.mean(axis=1)
    row_std = processed.std(axis=1)
    processed = processed.sub(row_mean, axis=0).div(row_std, axis=0)
    
    return processed


def industry_neutralize(factor_df, stock_to_industry):
    """
    行业中性化：因子值减去所在行业的当日均值
    参数:
        factor_df: 处理后的因子 DataFrame
        stock_to_industry: 字典，股票代码 -> 行业名称
    返回:
        中性化后的因子 DataFrame
    """
    neutralized = factor_df.copy()
    
    for date in neutralized.index:
        row = neutralized.loc[date].dropna()
        if len(row) < 10:
            continue
        temp = pd.DataFrame({
            'factor': row,
            'industry': [stock_to_industry.get(s, '未知') for s in row.index]
        })
        industry_mean = temp.groupby('industry')['factor'].transform('mean')
        neutralized.loc[date, temp.index] = temp['factor'] - industry_mean
    
    return neutralized