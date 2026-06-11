from pathlib import Path
import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

# saved reg model path
MODEL_PATHS = {
    "XGBoost": BASE_DIR / "models" / "xgboost_model.joblib",
    "LightGBM": BASE_DIR / "models" / "lightgbm_model.joblib"
}

# saved scaler path
SCALER_PATHS = {
    "XGBoost": BASE_DIR / "scalers" / "xgboost_scaler.joblib",
    "LightGBM": BASE_DIR / "scalers" / "lightgbm_scaler.joblib"
}

# columns needed by the model
FEATURE_COLS = [
    "sma_20", "sma_50", "sma_diff",
    "rsi_14",
    "macd", "macd_signal", "macd_hist",
    "atr_14", "atr_price_volatility",
    "bb_mid_20", "bb_upper_20", "bb_lower_20",
    "bb_price_volatility", "bb_pctb_20",
    "adx_14", "di_plus_14", "di_minus_14",
    "mfi_14", "obv", "ad_line", "cci_20",
    "willr_14", "stoch_k", "stoch_d",
    "ultosc", "ht_dcperiod",
]

# cols we want to keep and add back later if they exist
META_COLS = [
    "date", "ticker", "entry_price", "cash_per_trade"
]


# function to read the selected file
def load_input_file(file_path):
    try:
        if file_path.endswith(".csv"):
            input_df = pd.read_csv(file_path)
        elif file_path.endswith(".xlsx") or file_path.endswith(".xls"):
            input_df = pd.read_excel(file_path)
        elif file_path.endswith(".parquet") or file_path.endswith(".parquet"):
            input_df = pd.read_parquet(file_path)
        else:
            return None, "Unsupported file format"

        return input_df, "Success"

    except Exception as error:
        return None, f"Failed to load file: {error}"


# function that loads the selected model
def load_model(model_name):
    try:
        print(model_name)
        model_path = MODEL_PATHS.get(model_name)
        print(model_path)
        if not model_path:
            return None, "Selected model is not valid"

        model = joblib.load(model_path)
        return model, "Success"

    except Exception as error:
        return None, f"Failed to load model: {error}"


# function that loads the selected scaler
def load_scaler(model_name):
    try:
        scaler_path = SCALER_PATHS.get(model_name)

        if not scaler_path:
            return None, "Selected scaler was not found"

        scaler = joblib.load(scaler_path)
        return scaler, "Success"

    except Exception as error:
        return None, f"Failed to load scaler: {error}"


# function that handles cleaning the selected file and prepare only the features needed for prediction
def prepare_prediction_data(input_df):
    try:
        working_df = input_df.copy()
        # save  meta data needed for display
        meta_df = working_df[[col for col in META_COLS if col in working_df.columns]].copy()

        # clean nan inf only for needed model columns
        working_df.replace([np.inf, -np.inf], np.nan, inplace=True)
        missing_features = [col for col in FEATURE_COLS if col not in working_df.columns]

        if missing_features:
            return None, None, "Important feature columns are missing, Please review the ReadMe."

        working_df.dropna(subset=FEATURE_COLS, inplace=True)

        # get model input
        X = working_df[FEATURE_COLS].astype(float)

        # keep the same cleaned rows only
        meta_df = meta_df.loc[X.index].reset_index(drop=True)

        if X.empty:
            return None, None, "No valid rows found after cleaning"

        return meta_df, X, "Success"

    except KeyError as error:
        return None, None, f"Missing required column: {error}"

    except Exception as error:
        return None, None, f"Failed to prepare file: {error}"


# functions that handles bucket creation
def create_reg_buckets(filtered_df):
    gold_df = filtered_df[filtered_df["reg_pred_target"] >= 0.10].copy()
    silver_df = filtered_df[
        (filtered_df["reg_pred_target"] >= 0.05) &
        (filtered_df["reg_pred_target"] < 0.10)
    ].copy()
    bronze_df = filtered_df[
        (filtered_df["reg_pred_target"] > 0) &
        (filtered_df["reg_pred_target"] < 0.05)
    ].copy()

    return gold_df, silver_df, bronze_df

def run_prediction(file_path, model_name):
    input_df, message = load_input_file(file_path)
    if input_df is None:
        return None, message, True

    meta_df, X, message = prepare_prediction_data(input_df)
    if X is None:
        return None, message, True

    model, message = load_model(model_name)
    if model is None:
        return None, message, True
    if model_name == "XGBoost":
        print("XGBoost booster:", model.get_xgb_params().get("booster"))

    scaler, message = load_scaler(model_name)
    if scaler is None:
        return None, message, True

    try:
        X_scaled = scaler.transform(X.values)
        reg_preds = model.predict(X_scaled)

        prediction_df = meta_df.copy()
        prediction_df["reg_pred_target"] = reg_preds

        # keep only positive predictions
        reg_filtered = prediction_df[prediction_df["reg_pred_target"] > 0].copy()

        gold_df, silver_df, bronze_df = create_reg_buckets(reg_filtered)

        results = {
            "gold"  : gold_df,
            "silver": silver_df,
            "bronze": bronze_df
        }

        return results, "Prediction completed successfully", False

    except Exception as error:
        return None, f"Prediction failed: {error}", True