import numpy as np
import pandas as pd
import joblib
import shap
import matplotlib.pyplot as plt

from xgboost import XGBRegressor, XGBClassifier
from lightgbm import LGBMRegressor, LGBMClassifier
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, precision_score, recall_score, confusion_matrix

from sklearn.preprocessing import StandardScaler

from library.feature_engineering import feature_engineering_nd_data_cleaning
from library.generate_metrics import perf_matrix_generation



def get_models(ml_model):

    if ml_model == "xgboost":
        reg_model = XGBRegressor(
            n_estimators     = 800,
            max_depth        = 6,
            learning_rate    = 0.05,
            subsample        = 0.8,
            colsample_bytree = 0.8,
            reg_alpha        = 0.0,
            reg_lambda       = 1.0,
            objective        = "reg:squarederror",
            random_state     = 42,
            n_jobs           = -1
        )

        cls_model = XGBClassifier(
            n_estimators     = 800,
            max_depth        = 6,
            learning_rate    = 0.05,
            subsample        = 0.8,
            colsample_bytree = 0.8,
            reg_alpha        = 0.0,
            reg_lambda       = 1.0,
            objective        = "binary:logistic",
            eval_metric      = "logloss",
            random_state     = 42,
            n_jobs           = -1
        )

    elif ml_model == "lightgbm":
        reg_model = LGBMRegressor(
            n_estimators     = 800,
            max_depth        = 6,
            learning_rate    = 0.05,
            subsample        = 0.8,
            colsample_bytree = 0.8,
            reg_alpha        = 0.0,
            reg_lambda       = 1.0,
            random_state     = 42,
            n_jobs           = -1
        )

        cls_model = LGBMClassifier(
            n_estimators     = 800,
            max_depth        = 6,
            learning_rate    = 0.05,
            subsample        = 0.8,
            colsample_bytree = 0.8,
            reg_alpha        = 0.0,
            reg_lambda       = 1.0,
            objective        = "binary",
            random_state     = 42,
            n_jobs           = -1
        )

    elif ml_model == "randomforest":
        reg_model = RandomForestRegressor(
            n_estimators    = 500,
            max_depth       = 6,
            random_state    = 42,
            n_jobs          = -1
        )

        cls_model = RandomForestClassifier(
            n_estimators    = 500,
            max_depth       = 6,
            random_state    = 42,
            n_jobs          = -1
        )

    return reg_model, cls_model


def save_model(model, path):
    joblib.dump(model, path)


def save_feature_importance_and_shap(model, X_test_df, output_prefix):
    print(f"Saving feature importance for {output_prefix}")

    feature_importance = pd.DataFrame({ "feature": X_test_df.columns,
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)

    feature_importance.to_csv( f"output/analysis/{output_prefix}_feature_importance.csv", index=False)

    print(f"Saving SHAP analysis for {output_prefix}")

    explainer   = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test_df)

    shap.summary_plot(shap_values, X_test_df, show=False)
    plt.savefig(f"output/analysis/{output_prefix}_shap_summary.png")
    plt.close()

    print(f"Saved SHAP summary plot for {output_prefix}")


def train_xgb_and_save(all_trades_df, ml_model='xgboost', file_name='long.csv', base_name='', train_split=0.8,):

    reg_model_path  = f"output/ml_models/{base_name}{ml_model}_{file_name}_regressor.joblib"
    cls_model_path  = f"output/ml_models/{base_name}{ml_model}_{file_name}_classifier.joblib"
    scaler_path     = f"output/scalers/{base_name}{ml_model}_{file_name}_scaler.joblib"
    preds_path      = f"output/predictions/{base_name}{ml_model}_{file_name}_predictions.csv"
    cls_cm_path     = f"output/analysis/{base_name}{ml_model}_{file_name}_classifier_confusion_matrix.csv"

    dropped_col_df, y, X = feature_engineering_nd_data_cleaning(all_trades_df)

    y_cls = (y > 0).astype(int)

    train_rows = int(len(X) * train_split)
    # save train and test data 
    X_train     = X.iloc[:train_rows].values
    X_test      = X.iloc[train_rows:].values
    #  save the train and test= targets for reg
    y_train     = y.iloc[:train_rows].values
    y_test      = y.iloc[train_rows:].values
    #  save the train and test= targets for clasifier
    y_cls_train = y_cls.iloc[:train_rows].values
    y_cls_test  = y_cls.iloc[train_rows:].values

    # keep the dropped row for test 
    test_meta = dropped_col_df.iloc[train_rows:].reset_index(drop=True)

    scaler  = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test  = scaler.transform(X_test)

    X_test_df = pd.DataFrame(X_test, columns=X.columns)

    reg_model, cls_model = get_models(ml_model)

    # ================================================== REG
    # train 
    reg_model.fit(X_train, y_train)
    # predict
    reg_preds = reg_model.predict(X_test)

     # get and print metrics
    rmse = np.sqrt(mean_squared_error(y_test, reg_preds))
    mae  = mean_absolute_error(y_test, reg_preds)
    r2   = r2_score(y_test, reg_preds)



    reg_gain_correct = ((reg_preds > 0) & (y_test > 0)).sum()
    reg_loss_correct = ((reg_preds < 0) & (y_test < 0)).sum()
    reg_sign_accuracy = (np.sign(reg_preds) == np.sign(y_test)).mean()



    # ================================================== CLASSIFIER
    # train
    cls_model.fit(X_train, y_cls_train)
    # predict
    cls_preds = cls_model.predict(X_test)
    cls_pred_prob = cls_model.predict_proba(X_test)[:, 1]
    # get and print metrics
    precision   = precision_score(y_cls_test, cls_preds, zero_division=0)
    recall      = recall_score(y_cls_test, cls_preds, zero_division=0)
    cm          = confusion_matrix(y_cls_test, cls_preds)



    cm_df = pd.DataFrame( cm, index=["actual_loss", "actual_gain"], columns=["pred_loss", "pred_gain"] )
    cm_df.to_csv(cls_cm_path)

    # save models
    save_model(reg_model, reg_model_path)
    save_model(cls_model, cls_model_path)
    joblib.dump(scaler, scaler_path)

    print(f"\nSaved regressor in {reg_model_path}")
    print(f"Saved classifier in  {cls_model_path}")
    print(f"Saved scaler in      {scaler_path}")

    # save predictions
    prediction_df = test_meta.copy()
    prediction_df["reg_pred_target"] = reg_preds
    prediction_df["cls_pred_class"]  = cls_preds
    prediction_df["cls_pred_prob"]   = cls_pred_prob
    prediction_df["true_target"]     = y_test
    prediction_df["true_class"]      = y_cls_test

    prediction_df.to_csv(preds_path, index=False)
    print(f"Saved predictions to {preds_path}")

    # filter using both models reg + cls
    print("\nPre Train data Metrics")
    baseline_matrix = perf_matrix_generation(prediction_df, "pre_train_")
    # REG ONLY METRICS
    print("\nReg Post Train data Metrics")
    filtered = prediction_df[ (prediction_df["reg_pred_target"] > 0) ]
    reg_pred_matrix = perf_matrix_generation(filtered, f"{base_name}_reg_post_train_")
    print("\n")
    # CLS ONLY METRICS
    print("\cls Post Train data Metrics")
    filtered = prediction_df[(prediction_df["cls_pred_class"] == 1)]
    cls_pred_matrix = perf_matrix_generation(filtered, f"{base_name}_csl_post_train_")
    print("\n")
    # CLS + REG COMBINATIONS METRICS
    print("\ncombined filter Post Train data Metrics")
    filtered = prediction_df[(prediction_df["reg_pred_target"] > 0) &(prediction_df["cls_pred_class"] == 1)]
    combined_pred_matrix = perf_matrix_generation(filtered, f"{base_name}_combined_post_train_")
    print("\n")

    # save analysis 
    save_feature_importance_and_shap(reg_model, X_test_df, f"{base_name}{ml_model}_{file_name}_regressor")

    save_feature_importance_and_shap( cls_model, X_test_df, f"{base_name}{ml_model}_{file_name}_classifier" )
