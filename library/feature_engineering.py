import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler


def feature_engineering_nd_data_cleaning(all_trades_df):

    
    all_trades_df["target"] = all_trades_df["net_pnl"] / all_trades_df["cash_per_trade"]


    # normalize sma which are price based to distances
    all_trades_df["dist_sma_20"]  = (all_trades_df["close"] - all_trades_df["sma_20"]) / all_trades_df["close"]
    all_trades_df["dist_sma_50"]  = (all_trades_df["close"] - all_trades_df["sma_50"]) / all_trades_df["close"]
    all_trades_df["dist_sma_200"] = (all_trades_df["close"] - all_trades_df["sma_200"]) / all_trades_df["close"]


    # scaling the macd histogram
    all_trades_df["macd_hist_pct"] = all_trades_df["macd_hist"] / all_trades_df["close"]

    # columns to drop
    drop_cols = [
        "date","ticker", "net_pnl", "exit_price", "quantity",
        "cash_per_trade", "entry_price"
    ]
    #  save the columns before dropping them
    dropped_columns = all_trades_df[drop_cols].copy()
    # drop the columns we dont need 
    all_trades_df.drop(columns=drop_cols, inplace=True, errors="ignore")
    
    feature_cols = [
        "sma_diff",
        "dist_sma_20", "dist_sma_50", "dist_sma_200",
        "rsi_14",
        "macd", "macd_signal", "macd_hist", "macd_hist_pct",
        "atr_14", "atr_price_volatility",
        "bb_mid_20", "bb_upper_20", "bb_lower_20",
        "bb_price_volatility", "bb_pctb_20",
        "adx_14", "di_plus_14", "di_minus_14",
    ]


    # cleaning na nan and inf
    all_trades_df.replace([np.inf, -np.inf], np.nan, inplace=True)
    all_trades_df.dropna(subset=feature_cols + ["target"], inplace=True)

    X = all_trades_df[feature_cols].astype(float)
    y_reg   = all_trades_df["target"].astype(float)   

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    print("ML dataset ready:")

    return dropped_columns, y_reg, scaler, X_scaled