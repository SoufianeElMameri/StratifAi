from pathlib import Path
import pandas as pd
from ta.trend import SMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange, BollingerBands
import numpy as np

from library.generate_metrics import perf_matrix_generation
# path to ohlcs
ohlc_path = Path("60minute")
output_trade_path   = Path("output/trades")
output_metrics_path = Path("output/metrics")


def validate_ohlc(ohlc_df):
    if len(ohlc_df) < 1500:
        print('skipping ticker, ohlc size is too small...')
        return False
    return True
# function that takes in and ohlc and prepares it for the backtester
def prepare_ohlc(ohlc_df):
    #drop unnecessary columns
    ohlc_df.drop(columns=["vw", "n"], inplace=True)
    # transform time from ms to datetime format 
    ohlc_df["t"] = pd.to_datetime(ohlc_df["t"], unit="ms")
    # rename columns for ease of use
    ohlc_df.rename(columns={
        "o": "open",
        "h": "high",
        "l": "low",
        "c": "close",
        "v": "volume",
        "t": "date"
    }, inplace=True)

    # keep only weekdays bars 
    ohlc_df = ohlc_df[ohlc_df["date"].dt.weekday < 5]

    # market open time and market close time
    start_time = pd.to_datetime("09:30").time()
    end_time   = pd.to_datetime("16:00").time()

    # keep only open market bars remove outside trading market bars
    times = ohlc_df["date"].dt.time
    ohlc_df = ohlc_df[(times >= start_time) & (times <= end_time)]
    #add trading indecators to the ohlcs
    ohlc_df= add_trading_indecators(ohlc_df)
    return ohlc_df

# function that adds all the neccessary features for the backtester and ml mdoels
def add_trading_indecators(ohlc_df):
    # adding the sma bands 
    fast,mid, slow = 20, 50, 200
    ohlc_df[f"sma_{fast}"] = SMAIndicator(close=ohlc_df["close"], window=fast).sma_indicator()
    ohlc_df[f"sma_{mid}"] = SMAIndicator(close=ohlc_df["close"], window=mid).sma_indicator()
    ohlc_df[f"sma_{slow}"] = SMAIndicator(close=ohlc_df["close"], window=slow).sma_indicator()

    # calculating the difference in the bands
    ohlc_df["sma_diff"] = ohlc_df[f"sma_{fast}"] - ohlc_df[f"sma_{slow}"]
    # get the previous sma difference
    prev_diff = ohlc_df["sma_diff"].shift(1)
    # check if the current difference is the opposite of the previous difference  (signal a crossover)
    ohlc_df["cross_up"] = (prev_diff <= 0) & (ohlc_df["sma_diff"] > 0)
    ohlc_df["cross_up"] = ohlc_df["cross_up"].astype(int)
    # check if the current difference is the opposite of the previous difference  (signal a crossover)
    ohlc_df["cross_down"] = (prev_diff >= 0) & (ohlc_df["sma_diff"] < 0)
    ohlc_df["cross_down"] = ohlc_df["cross_down"].astype(int)
    # calcualte the crossing signal to easly backtest 1 = buy  -1 = sell 
    ohlc_df["cross_signal"] = ohlc_df["cross_up"] - ohlc_df["cross_down"]
    # drop uneccessary columns
    ohlc_df.drop(columns=["cross_up", "cross_down"], inplace=True)

    # add RSI indecator
    ohlc_df["rsi_14"] = RSIIndicator(close=ohlc_df["close"], window=14).rsi()

    # add MACD indecator
    macd = MACD(close=ohlc_df["close"], window_slow=26, window_fast=12, window_sign=9)
    ohlc_df["macd"] = macd.macd()
    ohlc_df["macd_signal"] = macd.macd_signal()
    ohlc_df["macd_hist"] = macd.macd_diff()

    #  add ATR indecator
    atr = AverageTrueRange(high=ohlc_df["high"], low=ohlc_df["low"], close=ohlc_df["close"], window=14)
    ohlc_df["atr_14"] = atr.average_true_range()
    # calculate the price volatility relative to the atr
    ohlc_df["atr_price_volatility"] = ohlc_df["atr_14"] / ohlc_df["close"]

    # add boilinger bands
    bb = BollingerBands(close=ohlc_df["close"], window=20, window_dev=2)
    ohlc_df["bb_mid_20"] = bb.bollinger_mavg()
    ohlc_df["bb_upper_20"] = bb.bollinger_hband()
    ohlc_df["bb_lower_20"] = bb.bollinger_lband()
    # calculate the price volatilitiy relative to the bb 
    ohlc_df["bb_price_volatility"] = (ohlc_df["bb_upper_20"] - ohlc_df["bb_lower_20"]) / ohlc_df["bb_mid_20"]
    ohlc_df["bb_pctb_20"] = bb.bollinger_pband()

    # add ADX indecator
    adx = ADXIndicator(high=ohlc_df["high"], low=ohlc_df["low"], close=ohlc_df["close"], window=14)
    ohlc_df["adx_14"] = adx.adx()
    ohlc_df["di_plus_14"] = adx.adx_pos()
    ohlc_df["di_minus_14"] = adx.adx_neg()

    # drops NANs
    ohlc_df = ohlc_df.dropna().reset_index(drop=True)

    return ohlc_df

import pandas as pd

def backtest_cross_signal_fixed_rr(ticker, ohlc_df, trade_direction):
    print(f'Backtesting {ticker}')

    risk_to_reward = 2
    cash_per_trade = 100
    trades = []

    

    entry_row_snapshot = None
    
    in_position = False
    entry_price = None
    stop_loss = None
    take_profit = None
    entry_cost = None
    position_quantity = None
    
    position_direction = ''

    for idx, current_row in ohlc_df.iterrows():
        bar_low   = current_row["low"]
        bar_high  = current_row["high"]
        bar_close = current_row["close"]
        #=========================================================================== ENTRY
        # check if we are currently inside a position befpre entring a new one 
        if not in_position:
            if current_row["cross_signal"] == 1 and trade_direction in ["long", "both"]:

                entry_price = float(current_row["close"])
                stop_loss = float(current_row["low"])

                risk_per_unit = entry_price - stop_loss
                if risk_per_unit <= 0:
                    continue 
                position_quantity = cash_per_trade / risk_per_unit
                position_direction = 'long'
                # gives us a 1.5 risk to reward 
                take_profit = entry_price + (risk_to_reward * risk_per_unit)

                 # save full feature row at entry
                entry_row_snapshot = current_row 

                in_position = True

            if current_row["cross_signal"] == -1 and trade_direction in ["short", "both"]:

                entry_price = float(current_row["close"])
                stop_loss = float(current_row["high"])

                risk_per_unit =  stop_loss - entry_price
                if risk_per_unit <= 0:
                    continue 
                position_quantity = cash_per_trade / risk_per_unit
                position_direction = 'short'
                # gives us a 1.5 risk to reward 
                take_profit = entry_price - (risk_to_reward * risk_per_unit)

                 # save full feature row at entry
                entry_row_snapshot = current_row 

                in_position = True

            continue

        #=========================================================================== EXIT CHECK

        if position_direction == "long":
            stop_loss_hit = bar_low <= stop_loss
            take_profit_hit = bar_high >= take_profit

        elif position_direction == "short":
            stop_loss_hit = bar_high >= stop_loss
            take_profit_hit = bar_low <= take_profit

        if not (stop_loss_hit or take_profit_hit):
            continue

        # we prioritize stop loss in case stop loss and tp hit at the same bar to be conservative
        if stop_loss_hit:
            exit_reason = "SL" 
            exit_price  = stop_loss
        else:
            exit_reason = "TP"
            exit_price  = take_profit
        # save exit price based on the type of exit
        if position_direction == "long":
            net_pnl = (exit_price - entry_price) * position_quantity
        else:  # short
            net_pnl = (entry_price - exit_price) * position_quantity
        # save data to the trade record
        trade_record = entry_row_snapshot.to_dict()
        trade_record.update({
            "ticker"            : ticker,
            "entry_price"       : entry_price,
            "stop_loss"         : stop_loss,
            "take_profit"       : take_profit,
            "risk_to_reward"    : risk_to_reward,

            "cash_per_trade"    : cash_per_trade,
            "quantity"          : position_quantity,
            "exit_price"        : exit_price,

            "net_pnl"           : net_pnl,
            "exit_reason"       : exit_reason
        })
        # append new trade to the trades lists
        trades.append(trade_record)

        # reseting position state
        in_position = False
        entry_row_snapshot = None

        entry_price = None
        stop_loss = None
        take_profit = None

        position_quantity = None
        entry_cost = None

    return pd.DataFrame(trades)


def backtest_cross_signal(ticker, ohlc_df, trade_direction):
    print(f'Backtesting {ticker}')

    risk_to_reward = 2
    cash_per_trade = 100
    trades = []

    

    entry_row_snapshot = None
    
    in_position = False
    entry_price = None
    stop_loss = None
    take_profit = None
    entry_cost = None
    position_quantity = None
    
    position_direction = ''

    for idx, current_row in ohlc_df.iterrows():
        bar_low   = current_row["low"]
        bar_high  = current_row["high"]
        bar_close = current_row["close"]
        #=========================================================================== ENTRY
        # check if we are currently inside a position befpre entring a new one 
        if not in_position:
            if current_row["cross_signal"] == 1 and trade_direction in ["long", "both"]:

                entry_price = float(current_row["close"])
                stop_loss = float(current_row["low"])

                risk_per_unit = entry_price - stop_loss
                if risk_per_unit <= 0:
                    continue 
                position_quantity = cash_per_trade / risk_per_unit
                position_direction = 'long'
                # gives us a 1.5 risk to reward 
                take_profit = entry_price + (risk_to_reward * risk_per_unit)

                 # save full feature row at entry
                entry_row_snapshot = current_row 

                in_position = True

            if current_row["cross_signal"] == -1 and trade_direction in ["short", "both"]:

                entry_price = float(current_row["close"])
                stop_loss = float(current_row["high"])

                risk_per_unit =  stop_loss - entry_price
                if risk_per_unit <= 0:
                    continue 
                position_quantity = cash_per_trade / risk_per_unit
                position_direction = 'short'
                # gives us a 1.5 risk to reward 
                take_profit = entry_price - (risk_to_reward * risk_per_unit)

                 # save full feature row at entry
                entry_row_snapshot = current_row 

                in_position = True

            continue

        #=========================================================================== EXIT CHECK

        if position_direction == "long":
            if current_row["cross_signal"] == -1:
                exit_price = bar_close
                net_pnl = (exit_price - entry_price) * position_quantity
            else :
                continue
        elif position_direction == "short":
            if current_row["cross_signal"] == 1:
                exit_price = bar_close
                net_pnl = (entry_price - exit_price) * position_quantity
            else :
                continue

        # save data to the trade record
        trade_record = entry_row_snapshot.to_dict()
        trade_record.update({
            "ticker"            : ticker,
            "entry_price"       : entry_price,
            "stop_loss"         : stop_loss,
            "take_profit"       : take_profit,
            "risk_to_reward"    : risk_to_reward,

            "cash_per_trade"    : cash_per_trade,
            "quantity"          : position_quantity,
            "exit_price"        : exit_price,

            "net_pnl"           : net_pnl,
        })
        # append new trade to the trades lists
        trades.append(trade_record)

        # reseting position state
        in_position = False
        entry_row_snapshot = None

        entry_price = None
        stop_loss = None
        take_profit = None

        position_quantity = None

    return pd.DataFrame(trades)


def main(trade_direction, test_name):
    # list to hold all trades from multiple tickers
    all_trades_list = []
    # read ticker by ticker
    for file in ohlc_path.glob("*.parquet"):
        # reacd ticker name
        ticker = file.stem
        # read ohlcv
        ohlc_df = pd.read_parquet(file)
        
        if not validate_ohlc(ohlc_df):
            continue
        #prepare the ticker ohlc for trading
        ohlc_df = prepare_ohlc(ohlc_df)
        # run backtest on long trades buy only 
        trades_df = backtest_cross_signal(ticker , ohlc_df, trade_direction)
        # append the trades to the all trades lsit
        all_trades_list.append(trades_df)
    # concatt the different df in the list into one df
    all_trades_df = pd.concat(all_trades_list, ignore_index=True) 
    # save the df
    all_trades_df.to_csv(f"{test_name}_all_trades.csv", index=False)
    perf_matrix_generation(all_trades_df, test_name)


if __name__ == "__main__":

    trade_direction = input('Please enter the trade direction u want to backtest\nlong / short / both:\n:')
    test_name       = input('Please enter the name of this test \n:')
    main(trade_direction, test_name)