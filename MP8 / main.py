'''
Important!
Enter your full name (as it appears on Canvas) and NetID.  
If you are working in a group (maximum of 3 members), include the full names and NetIDs of all your partners.  
If you're working alone, enter `None` for the partner fields.
'''

'''
Project: MP8
Student 1: Chenru, cwang975
Student 2: None, None
Student 3: None, None
'''

# Add imports used throughout the project here
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

class UserPredictor:

    def __init__(self):
        self.model = Pipeline([
            ("poly", PolynomialFeatures(degree=2, include_bias=False)),
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=2000)),
         ])
        self.feature_cols = None


    def _make_features(self, users_df, logs_df):
        df = users_df.drop(columns = ["names"]). copy()

        if "badge" in df.columns:
            df = pd.get_dummies(df, columns=["badge"], dtype=float)

        agg_df = (
            logs_df.groupby("user_id")
            .agg(
                visit_count=("url", "count"),
                total_seconds=("seconds", "sum"),
                avg_seconds=("seconds", "mean"),
                unique_pages=("url", "nunique"),
            )
            .reset_index()
        )

        page_sec = (
            logs_df.pivot_table(
                index="user_id",
                columns="url",
                values="seconds",
                aggfunc="sum",
                fill_value=0,
            )
            .add_prefix("sec_")
            .reset_index()
        )

        page_cnt = (
            logs_df.pivot_table(
                index="user_id",
                columns="url",
                values="seconds",
                aggfunc="count",
                fill_value=0,
            )
            .add_prefix("cnt_")
            .reset_index()
        )

        df = df.merge(agg_df, on="user_id", how="left")
        df = df.merge(page_sec, on="user_id", how="left")
        df = df.merge(page_cnt, on="user_id", how="left")

        df = df.fillna(0)

        if "sec_/laptop.html" in df.columns and "total_seconds" in df.columns:
            df["laptop_sec_ratio"] = df["sec_/laptop.html"] / (
                df["total_seconds"] + 1e-5
            )

        return df

    def fit(self, train_users, train_logs, train_y):
        feat_df = self._make_features(train_users, train_logs)

        y_aligned = train_y.set_index("user_id").reindex(feat_df["user_id"])["y"]
        y = y_aligned.astype(int).to_numpy()

        X_df = feat_df.drop(columns=["user_id"])
        self.feature_cols = list(X_df.columns)
        X = X_df.to_numpy(dtype=float)

        self.model.fit(X, y)

    def predict(self, test_users, test_logs):
        feat_df = self._make_features(test_users, test_logs)

        for col in self.feature_cols:
            if col not in feat_df.columns:
                feat_df[col] = 0.0

        X = feat_df[self.feature_cols].to_numpy(dtype=float)
        preds = self.model.predict(X)
        return np.asarray(preds, dtype=bool)
