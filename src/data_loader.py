"""
数据加载模块
用于读取本地 CSV 数据文件，供因子计算和回测调用
"""

import pandas as pd

def load_prices(path='data/hs300_prices.csv'):
    """加载沪深300价格矩阵"""
    return pd.read_csv(path, index_col=0, parse_dates=True)

def load_pe(path='data/pe_ttm.csv'):
    """加载滚动市盈率数据"""
    return pd.read_csv(path, index_col=0, parse_dates=True)

def load_pb(path='data/pb_mrq.csv'):
    """加载市净率数据"""
    return pd.read_csv(path, index_col=0, parse_dates=True)

def load_industry(path='data/industry.csv'):
    """加载行业分类数据"""
    return pd.read_csv(path)