
import numpy as np
import pandas as pd


def perf_matrix_generation(all_trades_df, test_name):
    matrix_df = pd.DataFrame()
    # calculate the number of trades in the trade file
    total_trades = len(all_trades_df)
    # calculate the win rate 
    wins = (all_trades_df["exit_reason"] == "TP").sum()
    win_rate = (wins / total_trades) * 100

    #  calculate the percantage return 
    all_trades_df["ret"] = all_trades_df["net_pnl"] / all_trades_df["cash_per_trade"]

    # calcualte the total return
    total_pnl = all_trades_df["net_pnl"].sum()
    total_capital = all_trades_df["cash_per_trade"].sum()
    total_return_pct = (total_pnl / total_capital) * 100

    # calculating gthe sharp ratio
    ret_mean = all_trades_df["ret"].mean()
    ret_std = all_trades_df["ret"].std(ddof=1)

    sharpe = (ret_mean / ret_std) * np.sqrt(total_trades) 

    # printing results
    print("\n============================ METRICS ============================")
    print("Total trades:         ", total_trades)
    print("Win rate (%):         ", win_rate)
    print("total_pnl:            ", total_pnl)
    print("Total return (%):     ", total_return_pct)
    print("Sharpe ratio:         ", sharpe) 

    matrix_df = pd.DataFrame([{
        "total_trades": total_trades,
        "win_rate": win_rate,
        "sharpe": sharpe,
        "total_return_pct": total_return_pct
    }])

    
    # SAVE MATRIX
    matrix_df.to_csv(f"{test_name}_matrix_df.csv")
