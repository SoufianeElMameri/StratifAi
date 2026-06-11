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

    cash_per_trade = 100
    trades = []

    entry_row_snapshot = None
    
    in_position = False
    entering_position = False
    
    entry_price = None
    position_quantity = None
    
    position_direction = ''

    for idx, current_row in ohlc_df.iterrows():
        bar_low   = current_row["low"]
        bar_high  = current_row["high"]
        bar_close = current_row["close"]
        bar_open  = current_row["open"]
        #=========================================================================== ENTRY
        # check if we are currently inside a position befpre entring a new one 
        if not in_position and not entering_position:
            if current_row["cross_signal"] == 1 and trade_direction in ["long", "both"]:
                position_direction = 'long'

                entering_position = True
                # save full feature row at entry
                entry_row_snapshot = current_row 
            if current_row["cross_signal"] == -1 and trade_direction in ["short", "both"]:
                position_direction = 'short'

                entering_position = True
                # save full feature row at entry
                entry_row_snapshot = current_row 

            continue
        if entering_position:
            if position_direction == 'long':
                
                entry_price = bar_open
                in_position = True
                entering_position = False

                position_quantity = cash_per_trade / entry_price

                continue 

            if position_direction == 'short':
                entry_price = bar_open
                in_position = True
                entering_position = False

                position_quantity = cash_per_trade / entry_price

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
            "cash_per_trade"    : cash_per_trade,
            "quantity"          : position_quantity,
            "exit_price"        : exit_price,
            "net_pnl"           : net_pnl,
        })
        # append new trade to the trades lists
        trades.append(trade_record)

        # reseting position state
        in_position = False
        entering_position = False
        entry_row_snapshot = None

        entry_price = None
        position_quantity = None

    return pd.DataFrame(trades)