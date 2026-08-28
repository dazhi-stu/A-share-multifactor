"""
回测引擎模块
实现月度调仓、等权持有、交易成本扣除等功能
"""

import pandas as pd
import numpy as np


def get_monthly_dates(prices):
    """获取每个月的最后一个交易日"""
    monthly_dates = prices.index.to_series().groupby(
        prices.index.to_period('M')
    ).last()
    return pd.to_datetime(monthly_dates)


def select_low_vol_stocks(volatility, date, n=30):
    """在指定日期选择波动率最低的N只股票"""
    vol_today = volatility.loc[date].dropna()
    if len(vol_today) < n:
        return list(vol_today.index)
    return list(vol_today.nsmallest(n).index)


def run_backtest(prices, holdings_signal, initial_capital=1_000_000,
                 commission_rate=0.0003, stamp_tax=0.001):
    """
    执行回测
    参数:
        prices: 价格矩阵
        holdings_signal: 字典 {调仓日: 股票列表}
        initial_capital: 初始资金
        commission_rate: 佣金费率
        stamp_tax: 印花税率
    返回:
        portfolio_value: 组合净值序列
    """
    trade_dates = prices.index
    
    portfolio_value = pd.Series(index=trade_dates, dtype=float)
    portfolio_value.iloc[0] = initial_capital
    
    current_holdings = {}
    cash = initial_capital
    
    for date in trade_dates:
        if date in holdings_signal:
            target_stocks = holdings_signal[date]
            
            if len(target_stocks) == 0:
                total_value = cash
                for stock, shares in current_holdings.items():
                    if stock in prices.columns:
                        total_value += shares * prices.loc[date, stock]
                portfolio_value[date] = total_value
                continue
            
            # 卖出
            if current_holdings:
                for stock, shares in current_holdings.items():
                    if stock in prices.columns:
                        sell_price = prices.loc[date, stock]
                        if not np.isnan(sell_price):
                            sell_value = shares * sell_price
                            cost = sell_value * (commission_rate + stamp_tax)
                            cash += sell_value - cost
                current_holdings = {}
            
            # 买入
            target_value = cash / len(target_stocks)
            for stock in target_stocks:
                buy_price = prices.loc[date, stock]
                if not np.isnan(buy_price):
                    shares = target_value / buy_price
                    cost = target_value * commission_rate
                    cash -= target_value + cost
                    current_holdings[stock] = shares
        
        # 计算当日市值
        total_value = cash
        for stock, shares in current_holdings.items():
            if stock in prices.columns:
                total_value += shares * prices.loc[date, stock]
        portfolio_value[date] = total_value
    
    return portfolio_value.dropna()