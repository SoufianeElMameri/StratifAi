# **StratifAI**



###### **Creator: Soufiane El Mameri**



###### What the system does



StratifAI is a trading decision-support app. It uses trained machine learning models to read a signal file, predict trade strength, and help the user select trades to save for later review. The app does not place live trades. It is used to rank and review possible trade candidates from prepared market data.

###### 

###### How to use the app

To run the app from vs - run the main.py

1. Log-in or signup to the system.
2. Pick the signal file you want to test.
3. Pick the trained model you want to use.
4. Press the Predict button.
5. Review the predicted trades shown in the table.
6. Select the trade rows you want to save.
7. Click the Save button at the bottom-right of the screen to save the selected trades.
8. Use Navigatin to check History screen to view saved predictions.
9. Use the filters to find a specific row or trade.
10. Use the arrow controls to move between other saved tables.
11. Log out when finished.



##### **Required indicator features IMPORTANT !!!**



The signal file must include the following indicators and derived features.



**Moving average features**



The system uses two simple moving averages:



* sma\_20
* sma\_50



These are calculated from the close price.



* sma\_diff
* cross\_signal



sma\_diff is the difference between the 20-period and 50-period moving averages.







**RSI**



* rsi\_14



RSI measures recent price strength over 14 periods.



**MACD**



* macd
* macd\_signal
* macd\_hist



MACD compares fast and slow moving averages.



**ATR**



* atr\_14
* atr\_price\_volatility



ATR measures price movement range over 14 periods. atr\_price\_volatility compares ATR to the close price, so volatility is scaled relative to price.



**Bollinger Bands**



* bb\_mid\_20
* bb\_upper\_20
* bb\_lower\_20
* bb\_price\_volatility
* bb\_pctb\_20



Bollinger Bands use a moving average and standard deviation bands around price. The app uses them to describe price position and volatility. bb\_price\_volatility measures the band width compared with the middle band. bb\_pctb\_20 shows where the close price sits inside the bands.



**ADX and directional indicators**



* adx\_14
* di\_plus\_14
* di\_minus\_14



ADX measures trend strength. The positive and negative directional indicators show whether upward or downward movement is stronger.



**Volume and money flow indicators**



* mfi\_14
* obv
* ad\_line



MFI uses price and volume to measure buying and selling pressure.

OBV tracks volume flow based on whether price closes up or down.

The accumulation/distribution line also uses price and volume to estimate buying or selling pressure.



**Momentum and oscillator indicators**



* cci\_20
* willr\_14
* stoch\_k
* stoch\_d
* ultosc



CCI compares price with its average level over time.

Williams percentage R and the stochastic oscillator show where the close price is compared with the recent high-low range.

The ultimate oscillator combines momentum across different periods.



**Cycle feature**



* ht\_dcperiod



This feature estimates the dominant cycle period from the close price. It is created using TA-Lib.



##### Adding the required indicators



A script file named trading\_indicator\_library is provided with the project. This file already contains the function needed to add all required indicator features.



The user does not need to calculate the indicators manually. They only need to use the provided function and pass in OHLC data.



After the function is used, the script adds the required indicator columns and returns a feature-ready table.





###### **FUTURE UPDATE:**

In future updates, 

The app will be able to handle the signal files without any indicators, and it will add the needed indicators automatically before predictions.

The app will have more analysis tools.

The app will include trade management tools.



Stay tuned!!!

