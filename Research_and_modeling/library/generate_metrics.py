
import numpy as np
import pandas as pd


def perf_matrix_generation(all_trades_df, test_name='default', output_metrics_path = "output/metrics"):
    matrix_df = pd.DataFrame()
    # calculate the number of trades in the trade file
    total_trades = len(all_trades_df)
    # calculate the win rate 
    wins = (all_trades_df["net_pnl"] > 0).sum()
    if total_trades > 0:
        win_rate = round((wins / total_trades) * 100, 1)
    else:
        win_rate = 0.0

    #  calculate the percantage return 
    all_trades_df["ret"] = all_trades_df["net_pnl"] / all_trades_df["cash_per_trade"]
    total_pnl = round(all_trades_df["net_pnl"].sum(), 1)
    avg_pct_per_trade = round(all_trades_df["ret"].mean(), 3)    


    # printing results
    # print("\n============================ METRICS ============================")
    # print("Total trades:         ", total_trades)
    # print("Win rate (%):         ", win_rate)
    # print("total_pnl:            ", total_pnl)
    # print("average % per trade.: ", avg_pct_per_trade)

    matrix_df = pd.DataFrame([{
        "total_trades": total_trades,
        "win_rate": win_rate,
        "total_pnl": total_pnl,
        "avg_pct_per_trade": avg_pct_per_trade
    }])

    
    # SAVE MATRIX
    matrix_df.to_csv(f"{output_metrics_path}/{test_name}_matrix_df.csv")
    return matrix_df
if __name__ == "__main__":
    all_trades_df = pd.read_csv('output/trades/fixedmok_all_trades.csv')
    perf_matrix_generation(all_trades_df, 'v2', 'output/metrics')