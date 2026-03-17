from pathlib import Path
import pandas as pd


from library.generate_metrics import perf_matrix_generation
from library.feature_engineering import feature_engineering_nd_data_cleaning
from library.backtester import backtest_cross_signal
from library.indicators_library import add_trading_indecators
from library.train_and_test_models import train_xgb_and_save


# path to ohlcs
ohlc_path           = Path("60minute")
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
    all_trades_df.to_csv(f"{output_trade_path}/{test_name}_all_trades.csv", index=False)
    perf_matrix_generation(all_trades_df, test_name, output_metrics_path)

    dropped_columns, y_reg, scaler, X_scaled = feature_engineering_nd_data_cleaning(all_trades_df)

def run_metrics_only():
    base_name = input("Please enter the base name:\n:")
    file_name = input("Enter trades CSV file name:\n:")
    all_trades_df = pd.read_csv(f"{output_trade_path}/{file_name}")

    perf_matrix_generation(all_trades_df, base_name, output_metrics_path)


def run_feature_engineering_only():
    base_name = input("Please enter the name of this test:\n:")
    file_name = input("Enter trades CSV file name:\n:")
    all_trades_df = pd.read_csv(f"{output_trade_path}/{file_name}")
    dropped_columns, y_reg, X = feature_engineering_nd_data_cleaning(all_trades_df)

    dropped_columns.to_parquet(f"output/ml_data/{base_name}_meta.parquet")
    X.to_parquet(f"output/ml_data/{base_name}_features.parquet")
    y_reg.to_frame("target").to_parquet(f"output/ml_data/{base_name}_target.parquet")

def run_feature_ml_training_and_test():
    ml_model = input("Choose Model to train\n1) Xgboost\n2) LightGBM\n3) Random Forest\n: ")
    
    if ml_model == "1":
        ml_model = "xgboost"
    elif ml_model == "2":
        ml_model = "lightgbm"
    elif ml_model == "3":
        ml_model = "random_forest"
    file_name = input("Enter trades CSV file name:\n:")
    base_name = input("Enter base name:\n:")
    all_trades_df = pd.read_csv(f"{output_trade_path}/{file_name}")
    reg_model, cls_model, scaler, prediction_df = train_xgb_and_save(all_trades_df, ml_model = ml_model, file_name= file_name, base_name=base_name)

def run_backtest_only():
    trade_direction = input("Please enter the trade direction:\nlong / short / both\n:")
    base_name = input("Please enter the name of this test:\n:")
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
    all_trades_df.to_csv(f"{output_trade_path}/{base_name}{trade_direction}.csv", index=False)
    perf_matrix_generation(all_trades_df, base_name, output_metrics_path)


def run_backtest_metrics_features():
    trade_direction = input("Please enter the trade direction:\nlong / short / both\n:")
    base_name = input("Please enter the name of this test:\n:")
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
    all_trades_df.to_csv(f"{output_trade_path}/{base_name}_v2.csv", index=False)
    perf_matrix_generation(all_trades_df, base_name, output_metrics_path)
    dropped_columns, y_reg, X_scaled = feature_engineering_nd_data_cleaning(all_trades_df)


if __name__ == "__main__":

    print("\n==================== MENU ====================")
    print("1) Backtest + Metrics + Feature Engineering")
    print("2) Backtest + metrics only ")
    print("3) Metrics only (from trades CSV)")
    print("4) Feature engineering only (from trades CSV)")
    print("5) Train Models")
    print("6) Predict")
    print("\n:")

    choice = input("Choose option (1/2/3/4) 0 to exit:\n:")

    if choice == "1":
        run_backtest_metrics_features()
    elif choice == "2":
        run_backtest_only()
    elif choice == "3":
        run_metrics_only()
    elif choice == "4":
        run_feature_engineering_only()
    elif choice == "5":
        run_feature_ml_training_and_test()
    elif choice == '0':
        print("Invalid choice. Exiting.")