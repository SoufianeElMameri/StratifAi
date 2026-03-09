import numpy as np
import pandas as pd
import joblib
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler

from library.feature_engineering import feature_engineering_nd_data_cleaning 
from library.generate_metrics import perf_matrix_generation 


def train_xgb_and_save(all_trades_df,
                       train_rows=17500,
                       model_path="output/ml_models/xgb_regressor.json",
                       scaler_path="output/scalers/scaler.joblib",
                       preds_path="output/predictions/predictions.csv",
                       dropped_col_df = None, y = None, scaler = None, X_scaled = None
                       ):
    # if no data pull new data using the trade df
    if dropped_col_df is None: 
        # engineer and filter
        dropped_col_df, y, X = feature_engineering_nd_data_cleaning(all_trades_df)
    # save train and test data 
    X_train = X.iloc[:train_rows].values
    X_test  = X.iloc[train_rows:].values
    #  save the train and test= targets
    y_train = y.iloc[:train_rows].values
    y_test  = y.iloc[train_rows:].values
    
    # keep the dropped row for test 
    test_meta = dropped_col_df.iloc[train_rows:].reset_index(drop=True)

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test  = scaler.transform(X_test)

    # train model
    model = XGBRegressor(
        n_estimators=800,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.0,
        reg_lambda=1.0,
        objective="reg:squarederror",
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)

    # predict on the test data
    preds = model.predict(X_test)

    # print metrics
    mse = mean_squared_error(y_test, preds)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)

    print("========== XGB REG RESULTS ==========")
    print(f"Train rows: {train_rows}")
    print(f"Test rows:  {len(X) - train_rows}")
    print(f"Prediction Error RMSE: {rmse:.6f}")
    print(f"Average Prediction Error MAE: {mae:.6f}")
    print(f"Model Explained Variance (R²): {r2:.6f}")

    # save model
    model.save_model(model_path)
    joblib.dump(scaler, scaler_path)

    print(f"Saved model  in {model_path}")
    print(f"Saved scaler in {scaler_path}")

    # save prediction and meta data
    prediction_df = test_meta.copy()
    prediction_df["pred_target"] = preds
    prediction_df["true_target"] = y_test
    prediction_df.to_csv(preds_path, index=False)
    print(f"Saved predictions to {preds_path}")
    print("\nPre Train data Metrics")
    perf_matrix_generation(prediction_df, "pre_train_")
    
    print("\nPost Train data Metrics")
    filtered = prediction_df[prediction_df["pred_target"] > 0]
    perf_matrix_generation(filtered, "post_train_")
    print("\n")

    return model, scaler, prediction_df
