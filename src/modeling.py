"""Tiền xử lý và dựng pipeline cho mô hình dự đoán giá thuê Airbnb Bangkok (biến mục tiêu log_price).

Mọi bước học từ dữ liệu (điền khuyết, chặn trên, chuẩn hoá, mã hoá one-hot) nằm trong Pipeline,
nên khi kiểm chéo hay GridSearchCV, các thống kê chỉ học trên phần huấn luyện của từng lần chia.
Các lớp tự viết nằm ở module này để pipeline lưu bằng joblib nạp lại được.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, PolynomialFeatures, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
MODEL_INPUT = ROOT / "data" / "processed" / "model_input.csv"

RANDOM_STATE = 42
TEST_SIZE = 0.2

TARGET = "log_price"
ID_COLS = ["id", "host_id"]
NON_FEATURE_COLS = ID_COLS + ["price", TARGET]

CAT_COLS = ["neighbourhood_cleansed", "property_type", "room_type"]
NUM_COLS = [
    "host_is_superhost", "host_listings_count", "host_has_profile_pic", "host_identity_verified",
    "latitude", "longitude", "accommodates", "bedrooms", "beds", "minimum_nights",
    "availability_30", "availability_60", "availability_90", "availability_365",
    "number_of_reviews", "number_of_reviews_ltm", "number_of_reviews_l30d", "availability_eoy",
    "number_of_reviews_ly", "estimated_occupancy_l365d",
    "review_scores_rating", "review_scores_accuracy", "review_scores_cleanliness", "review_scores_checkin",
    "review_scores_communication", "review_scores_location", "review_scores_value",
    "calculated_host_listings_count", "calculated_host_listings_count_entire_homes",
    "calculated_host_listings_count_private_rooms", "calculated_host_listings_count_shared_rooms",
    "reviews_per_month", "bathrooms", "bath_shared", "n_amenities",
    "has_pool", "has_gym", "has_kitchen", "has_washer", "has_workspace", "has_elevator", "has_free_parking",
    "has_self_checkin", "has_long_term", "has_balcony", "has_bathtub", "has_hot_tub", "has_view",
    "host_user_years", "host_years", "has_reviews", "long_stay",
]
FEATURES = CAT_COLS + NUM_COLS

# Điền khuyết: cột -> biến nhóm (trung vị theo nhóm, nhóm chưa gặp thì lấy trung vị chung)
REVIEW_SCORE_COLS = [c for c in NUM_COLS if c.startswith("review_scores_")]
GROUP_IMPUTE = {"beds": "accommodates", "bedrooms": "accommodates",
                "bathrooms": "room_type", "bath_shared": "room_type"}
# Chặn trên ở phân vị 99,9 (vài chỗ ở khai cả toà nhà)
CAP_COLS = ["bedrooms", "beds", "bathrooms"]
CAP_QUANTILE = 0.999

# Biến đếm lệch phải mạnh: lấy log1p trước khi chuẩn hoá cho các mô hình tuyến tính
SKEWED_COLS = [
    "host_listings_count", "minimum_nights", "number_of_reviews", "number_of_reviews_ltm",
    "number_of_reviews_l30d", "number_of_reviews_ly", "reviews_per_month",
    "calculated_host_listings_count", "calculated_host_listings_count_entire_homes",
    "calculated_host_listings_count_private_rooms", "calculated_host_listings_count_shared_rooms",
]
# Biến số chính đưa vào PolynomialFeatures: quy mô chỗ ở, vị trí, mức tiện nghi và đánh giá
POLY_COLS = ["accommodates", "bedrooms", "beds", "bathrooms", "latitude", "longitude",
             "n_amenities", "review_scores_rating", "host_years"]

CV_SCORING = {"r2": "r2", "rmse": "neg_root_mean_squared_error", "mae": "neg_mean_absolute_error"}


# ---------------------------------------------------------------- dữ liệu

def load_model_input(path=MODEL_INPUT):
    """Đọc data/processed/model_input.csv (ô đã điền ở notebook 02 để trống, chưa chặn trên)."""
    df = pd.read_csv(path)
    expected = set(NON_FEATURE_COLS + FEATURES)
    assert set(df.columns) == expected, sorted(set(df.columns) ^ expected)
    assert df["id"].is_unique
    return df


def split_data(df, test_size=TEST_SIZE, random_state=RANDOM_STATE):
    """Chia 80/20 ngẫu nhiên. X, y, nhóm đều có chỉ mục là id của chỗ ở.

    Trả về X_train, X_test, y_train, y_test, groups_train, groups_test (groups = host_id).
    """
    data = df.set_index("id")
    X, y, groups = data[FEATURES], data[TARGET], data["host_id"]
    return train_test_split(X, y, groups, test_size=test_size, random_state=random_state)


# ---------------------------------------------------------------- transformer tự viết

class GroupMedianImputer(BaseEstimator, TransformerMixin):
    """Điền khuyết bằng trung vị học trên tập huấn luyện.

    group_map: {cột: biến nhóm} điền trung vị của cột trong cùng nhóm (vd beds theo accommodates);
    nhóm không có trong tập huấn luyện, hoặc nhóm toàn ô trống, thì lấy trung vị chung của cột.
    median_cols: các cột điền bằng trung vị chung.
    """

    def __init__(self, group_map=None, median_cols=None):
        self.group_map = group_map
        self.median_cols = median_cols

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        group_map = self.group_map or {}
        cols = list(group_map) + [c for c in (self.median_cols or []) if c not in group_map]
        self.group_medians_ = {c: X.groupby(g)[c].median().dropna().to_dict() for c, g in group_map.items()}
        self.medians_ = X[cols].median().to_dict()
        self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        X = pd.DataFrame(X).copy()
        for c, g in (self.group_map or {}).items():
            X[c] = X[c].fillna(X[g].map(self.group_medians_[c]))
        for c, m in self.medians_.items():
            X[c] = X[c].fillna(m)
        return X

    def get_feature_names_out(self, input_features=None):
        return self.feature_names_in_


class QuantileCapper(BaseEstimator, TransformerMixin):
    """Chặn trên các cột ở phân vị `quantile` học trên tập huấn luyện (winsorize một phía)."""

    def __init__(self, cols=None, quantile=CAP_QUANTILE):
        self.cols = cols
        self.quantile = quantile

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.caps_ = X[list(self.cols or [])].quantile(self.quantile).to_dict()
        self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        X = pd.DataFrame(X).copy()
        for c, cap in self.caps_.items():
            X[c] = X[c].clip(upper=cap)
        return X

    def get_feature_names_out(self, input_features=None):
        return self.feature_names_in_


# ---------------------------------------------------------------- pipeline

def _clean_steps():
    return [
        ("impute", GroupMedianImputer(group_map=GROUP_IMPUTE, median_cols=REVIEW_SCORE_COLS)),
        ("cap", QuantileCapper(cols=CAP_COLS, quantile=CAP_QUANTILE)),
    ]


def _one_hot(drop_first):
    # Quận ít hơn 20 dòng gom thành một mức "hiếm"; mức chưa gặp khi dự đoán cũng vào mức đó
    return OneHotEncoder(drop="first" if drop_first else None, handle_unknown="infrequent_if_exist",
                         min_frequency=20, sparse_output=False)


def _log_scale():
    return Pipeline([("log1p", FunctionTransformer(np.log1p, feature_names_out="one-to-one")),
                     ("scale", StandardScaler())])


def make_linear_preprocessor(poly_degree=None):
    """Tiền xử lý cho mô hình tuyến tính: log1p biến đếm lệch, chuẩn hoá, one-hot bỏ mức đầu.

    poly_degree: nếu có, các cột POLY_COLS đi qua PolynomialFeatures bậc đó (chuẩn hoá trước và sau).
    """
    poly_cols = POLY_COLS if poly_degree else []
    skewed = [c for c in SKEWED_COLS if c not in poly_cols]
    plain = [c for c in NUM_COLS if c not in skewed and c not in poly_cols]
    transformers = []
    if poly_degree:
        transformers.append(("poly", Pipeline([
            ("scale", StandardScaler()),
            ("poly", PolynomialFeatures(degree=poly_degree, include_bias=False)),
            ("scale_poly", StandardScaler()),
        ]), poly_cols))
    transformers += [
        ("log_num", _log_scale(), skewed),
        ("num", StandardScaler(), plain),
        ("cat", _one_hot(drop_first=True), CAT_COLS),
    ]
    return ColumnTransformer(transformers, verbose_feature_names_out=False)


def make_tree_preprocessor():
    """Tiền xử lý cho rừng ngẫu nhiên: giữ nguyên biến số (cây không cần chuẩn hoá), one-hot đủ mức."""
    return ColumnTransformer([("num", "passthrough", NUM_COLS), ("cat", _one_hot(drop_first=False), CAT_COLS)],
                             verbose_feature_names_out=False)


def make_dummy():
    """Mô hình cơ sở: luôn dự đoán trung bình log_price của tập huấn luyện."""
    return Pipeline(_clean_steps() + [("prep", make_linear_preprocessor()),
                                      ("model", DummyRegressor(strategy="mean"))])


def make_linear():
    """Hồi quy tuyến tính đa biến trên toàn bộ biến đầu vào."""
    return Pipeline(_clean_steps() + [("prep", make_linear_preprocessor()), ("model", LinearRegression())])


def make_poly_ridge(degree=2, alpha=1.0):
    """Hồi quy đa thức (chỉ trên POLY_COLS) + Ridge. Tham số lưới: prep__poly__poly__degree, model__alpha."""
    return Pipeline(_clean_steps() + [("prep", make_linear_preprocessor(poly_degree=degree)),
                                      ("model", Ridge(alpha=alpha))])


def make_random_forest(n_estimators=300, max_features=1 / 3, min_samples_leaf=1, n_jobs=None,
                       random_state=RANDOM_STATE):
    """Rừng ngẫu nhiên. Tham số lưới: model__max_features, model__min_samples_leaf."""
    return Pipeline(_clean_steps() + [("prep", make_tree_preprocessor()),
                                      ("model", RandomForestRegressor(n_estimators=n_estimators,
                                                                      max_features=max_features,
                                                                      min_samples_leaf=min_samples_leaf,
                                                                      n_jobs=n_jobs,
                                                                      random_state=random_state))])


# ---------------------------------------------------------------- chỉ số

def regression_metrics(y_true_log, y_pred_log):
    """Chỉ số trên thang log và trên thang THB (sau khi exp)."""
    y_true_log, y_pred_log = np.asarray(y_true_log), np.asarray(y_pred_log)
    p_true, p_pred = np.exp(y_true_log), np.exp(y_pred_log)
    return {
        "r2": r2_score(y_true_log, y_pred_log),
        "rmse_log": float(np.sqrt(mean_squared_error(y_true_log, y_pred_log))),
        "mae_log": mean_absolute_error(y_true_log, y_pred_log),
        "mae_thb": mean_absolute_error(p_true, p_pred),
        "rmse_thb": float(np.sqrt(mean_squared_error(p_true, p_pred))),
        "mdape": float(np.median(np.abs(p_pred - p_true) / p_true) * 100),
    }


# ---------------------------------------------------------------- dùng cho demo

def make_listing(reference, **inputs):
    """Dựng một dòng đầu vào cho mô hình từ vài thông tin người dùng nhập.

    Cột không nhập lấy giá trị điển hình của các chỗ ở cùng loại phòng, rồi cùng quận, trong
    `reference` (trung vị với biến số, giá trị hay gặp nhất với biến phân loại), nên toạ độ là
    toạ độ điển hình của quận. Riêng beds, bedrooms, bathrooms, bath_shared nếu không nhập thì
    để trống cho pipeline tự điền theo nhóm.
    """
    unknown = set(inputs) - set(FEATURES)
    if unknown:
        raise ValueError(f"Cột không có trong mô hình: {sorted(unknown)}")
    ref = reference[FEATURES]
    for col in ("room_type", "neighbourhood_cleansed"):
        if col in inputs:
            same = ref[ref[col] == inputs[col]]
            if len(same):
                ref = same
    row = {c: ref[c].median() for c in NUM_COLS}
    row.update({c: ref[c].mode().iloc[0] for c in CAT_COLS})
    for c in GROUP_IMPUTE:
        row[c] = np.nan
    row.update(inputs)
    return pd.DataFrame([row], columns=FEATURES)
