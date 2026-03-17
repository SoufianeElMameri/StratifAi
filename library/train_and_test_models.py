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
            n_jobs           = -1,
            verbosity        = -1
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
            n_jobs           = -1,
            verbosity        = -1
        )

    elif ml_model == "randomforest":
        reg_model = RandomForestRegressor(
            n_estimators    = 500,
            max_depth       = 6,
            random_state    = 42,
            n_jobs          = -1,
            verbose         = 0
        )

        cls_model = RandomForestClassifier(
            n_estimators    = 500,
            max_depth       = 6,
            random_state    = 42,
            n_jobs          = -1,
            verbose         = 0
        )

    return reg_model, cls_model


def save_model(model, path):
    joblib.dump(model, path)

def create_reg_buckets(filtered_df):

    gold_df = filtered_df[filtered_df["reg_pred_target"] >= 0.10].copy()
    silver_df = filtered_df[(filtered_df["reg_pred_target"] >= 0.05) & (filtered_df["reg_pred_target"] < 0.10)].copy()
    bronze_df = filtered_df[(filtered_df["reg_pred_target"] > 0) & (filtered_df["reg_pred_target"] < 0.05)].copy()

    return gold_df, silver_df, bronze_df

def create_cls_buckets(filtered_df):

    gold_df = filtered_df[filtered_df["cls_pred_prob"] >= 0.80].copy()
    silver_df = filtered_df[(filtered_df["cls_pred_prob"] >= 0.65) & (filtered_df["cls_pred_prob"] < 0.80)].copy()
    bronze_df = filtered_df[(filtered_df["cls_pred_prob"] >= 0.50) & (filtered_df["cls_pred_prob"] < 0.65)].copy()

    return gold_df, silver_df, bronze_df

def create_combined_buckets(filtered_df):

    gold_df = filtered_df[(filtered_df["reg_pred_target"] >= 0.10) & (filtered_df["cls_pred_prob"] >= 0.80)].copy()
    silver_df = filtered_df[(filtered_df["reg_pred_target"] >= 0.05) & (filtered_df["reg_pred_target"] < 0.10) & (filtered_df["cls_pred_prob"] >= 0.65) & (filtered_df["cls_pred_prob"] < 0.80)].copy()
    bronze_df = filtered_df[(filtered_df["reg_pred_target"] > 0) & (filtered_df["reg_pred_target"] < 0.05) & (filtered_df["cls_pred_prob"] >= 0.50) & (filtered_df["cls_pred_prob"] < 0.65)].copy()
    
    return gold_df, silver_df, bronze_df

def save_feature_importance_and_shap(model, X_test_df, output_prefix):

    feature_importance = pd.DataFrame({ "feature": X_test_df.columns,
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)

    feature_importance.to_csv( f"output/analysis/{output_prefix}_feature_importance.csv", index=False)
    explainer   = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test_df)

    shap.summary_plot(shap_values, X_test_df, show=False)
    plt.savefig(f"output/analysis/{output_prefix}_shap_summary.png")
    plt.close()


def train_xgb_and_save(all_trades_df, ml_model='xgboost', file_name='long.csv', base_name='', train_split=0.8,dropped_col_df = None , X = None , y = None):
    file_name = file_name.split('.')[0]
    print(f'Runing {ml_model} on {file_name} trades')
    reg_model_path  = f"output/ml_models/{base_name}{ml_model}_{file_name}_regressor.joblib"
    cls_model_path  = f"output/ml_models/{base_name}{ml_model}_{file_name}_classifier.joblib"
    scaler_path     = f"output/scalers/{base_name}{ml_model}_{file_name}_scaler.joblib"
    preds_path      = f"output/predictions/{base_name}{ml_model}_{file_name}_predictions.csv"
    cls_cm_path     = f"output/analysis/{base_name}{ml_model}_{file_name}_classifier_confusion_matrix.csv"
    
    
    reg_feature_path = f"output/analysis/{base_name}{ml_model}_{file_name}_regressor_feature_importance.csv"
    cls_feature_path = f"output/analysis/{base_name}{ml_model}_{file_name}_classifier_feature_importance.csv"
    reg_shap_path    = f"output/analysis/{base_name}{ml_model}_{file_name}_regressor_shap_summary.png"
    cls_shap_path    = f"output/analysis/{base_name}{ml_model}_{file_name}_classifier_shap_summary.png"

    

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
    rmse = round(np.sqrt(mean_squared_error(y_test, reg_preds)), 2)
    mae  = round(mean_absolute_error(y_test, reg_preds), 2)
    r2   = round(r2_score(y_test, reg_preds), 2)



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
    precision = round(precision_score(y_cls_test, cls_preds, zero_division=0), 2)
    recall    = round(recall_score(y_cls_test, cls_preds, zero_division=0), 2)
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
    baseline_matrix = perf_matrix_generation(prediction_df, "pre_train_")
    # REG ONLY METRICS
    reg_filtered = prediction_df[ (prediction_df["reg_pred_target"] > 0) ]
    reg_pred_matrix = perf_matrix_generation(reg_filtered, f"{base_name}_reg_post_train_")
    # CLS ONLY METRICS
    cls_filtered = prediction_df[(prediction_df["cls_pred_class"] == 1)]
    cls_pred_matrix = perf_matrix_generation(cls_filtered, f"{base_name}_csl_post_train_")
    # CLS + REG COMBINATIONS METRICS
    combined_filtered = prediction_df[(prediction_df["reg_pred_target"] > 0) &(prediction_df["cls_pred_class"] == 1)]
    combined_pred_matrix = perf_matrix_generation(combined_filtered, f"{base_name}_combined_post_train_")
    
    reg_gold_df, reg_silver_df, reg_bronze_df = create_reg_buckets(reg_filtered)
    cls_gold_df, cls_silver_df, cls_bronze_df = create_cls_buckets(cls_filtered)
    combined_gold_df, combined_silver_df, combined_bronze_df = create_combined_buckets(combined_filtered)


    reg_gold_matrix = perf_matrix_generation(reg_gold_df, f"{base_name}_reg_gold_")

    reg_silver_matrix = perf_matrix_generation(reg_silver_df, f"{base_name}_reg_silver_")
    reg_bronze_matrix = perf_matrix_generation(reg_bronze_df, f"{base_name}_reg_bronze_")

    cls_gold_matrix = perf_matrix_generation(cls_gold_df, f"{base_name}_cls_gold_")
    cls_silver_matrix = perf_matrix_generation(cls_silver_df, f"{base_name}_cls_silver_")
    cls_bronze_matrix = perf_matrix_generation(cls_bronze_df, f"{base_name}_cls_bronze_")

    combined_gold_matrix = perf_matrix_generation(combined_gold_df, f"{base_name}_combined_gold_")
    combined_silver_matrix = perf_matrix_generation(combined_silver_df, f"{base_name}_combined_silver_")
    combined_bronze_matrix = perf_matrix_generation(combined_bronze_df, f"{base_name}_combined_bronze_")
    # save analysis 
    save_feature_importance_and_shap(reg_model, X_test_df, f"{base_name}{ml_model}_{file_name}_regressor")

    save_feature_importance_and_shap( cls_model, X_test_df, f"{base_name}{ml_model}_{file_name}_classifier" )
    
    results = {
        "regression_results": {
            "metrics": {
                "rmse": rmse,
                "mae": mae,
                "r2": r2,
                "gain_correct": reg_gain_correct,
                "loss_correct": reg_loss_correct,
                "sign_accuracy": reg_sign_accuracy
            },
            "unfiltered_matrix": baseline_matrix,
            "filtered_matrix": reg_pred_matrix,
            "bucket_matrices": {
                "gold": reg_gold_matrix,
                "silver": reg_silver_matrix,
                "bronze": reg_bronze_matrix
            },
            "filtered_df": reg_filtered,
            "bucket_dfs": {
                "gold": reg_gold_df,
                "silver": reg_silver_df,
                "bronze": reg_bronze_df
            }
        },

        "classification_results": {
            "metrics": {
                "precision": precision,
                "recall": recall,
                "confusion_matrix": cm_df
            },
            "unfiltered_matrix": baseline_matrix,
            "filtered_matrix": cls_pred_matrix,
            "bucket_matrices": {
                "gold": cls_gold_matrix,
                "silver": cls_silver_matrix,
                "bronze": cls_bronze_matrix
            },
            "filtered_df": cls_filtered,
            "bucket_dfs": {
                "gold": cls_gold_df,
                "silver": cls_silver_df,
                "bronze": cls_bronze_df
            }
        },

        "combined_results": {
            "unfiltered_matrix": baseline_matrix,
            "filtered_matrix": combined_pred_matrix,
            "bucket_matrices": {
                "gold": combined_gold_matrix,
                "silver": combined_silver_matrix,
                "bronze": combined_bronze_matrix
            },
            "filtered_df": combined_filtered,
            "bucket_dfs": {
                "gold": combined_gold_df,
                "silver": combined_silver_df,
                "bronze": combined_bronze_df
            }
        },

        "prediction_df": prediction_df,

        "saved_paths": {
            "predictions": preds_path,
            "classifier_confusion_matrix": cls_cm_path,
            "reg_feature_importance": reg_feature_path,
            "cls_feature_importance": cls_feature_path,
            "reg_shap_summary": reg_shap_path,
            "cls_shap_summary": cls_shap_path
        }
    }

    return reg_model, cls_model, scaler, prediction_df, results
