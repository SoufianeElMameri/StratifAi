from ta.trend import SMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange, BollingerBands
import numpy as np
import talib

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

    # money flow index 
    ohlc_df["mfi_14"] = talib.MFI(
        ohlc_df["high"],
        ohlc_df["low"],
        ohlc_df["close"],
        ohlc_df["volume"],
        timeperiod=14
    )
    # balance volume
    ohlc_df["obv"] = talib.OBV(
        ohlc_df["close"],
        ohlc_df["volume"]
    )
    # chaikin money flow
    mf_multiplier = ( (ohlc_df["close"] - ohlc_df["low"]) - (ohlc_df["high"] - ohlc_df["close"])) / (ohlc_df["high"] - ohlc_df["low"])

    mf_volume = mf_multiplier * ohlc_df["volume"]

    ohlc_df["cmf_20"] = ( mf_volume.rolling(20).sum() / ohlc_df["volume"].rolling(20).sum())

    # accumulation distribution
    ohlc_df["ad_line"] = talib.AD(
        ohlc_df["high"],
        ohlc_df["low"],
        ohlc_df["close"],
        ohlc_df["volume"]
    )
    # commodity channel index
    ohlc_df["cci_20"] = talib.CCI(
        ohlc_df["high"],
        ohlc_df["low"],
        ohlc_df["close"],
        timeperiod=20
    )
    # williams %r
    ohlc_df["willr_14"] = talib.WILLR(
        ohlc_df["high"],
        ohlc_df["low"],
        ohlc_df["close"],
        timeperiod=14
    )
    # stochastic oscillator
    slowk, slowd = talib.STOCH(
        ohlc_df["high"],
        ohlc_df["low"],
        ohlc_df["close"]
    )

    ohlc_df["stoch_k"] = slowk
    ohlc_df["stoch_d"] = slowd

    # ultimate oscillator
    ohlc_df["ultosc"] = talib.ULTOSC(
        ohlc_df["high"],
        ohlc_df["low"],
        ohlc_df["close"]
    )

    # hilber transform dominant cycle period
    ohlc_df["ht_dcperiod"] = talib.HT_DCPERIOD(
        ohlc_df["close"]
    )

    # drops NANs
    ohlc_df = ohlc_df.dropna().reset_index(drop=True)

    return ohlc_df


