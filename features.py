"""Feature engineering shared by the notebook, the saved model and the Streamlit app.

Kept in its own module so the pickled pipeline can be loaded anywhere
(a function defined inside a notebook is pickled as __main__.<name> and
fails to load in app.py).
"""
import pandas as pd

RAW_FEATURES = ["age", "sex", "bmi", "children", "smoker", "region"]
CATEGORICAL = ["sex", "region"]
ENGINEERED_NUMERIC = [
    "age", "age_sq", "bmi", "children",
    "is_smoker", "is_obese", "smoker_obese", "smoker_bmi",
]


def add_features(X):
    """Add domain features. Key one: smoker x obesity interaction."""
    X = pd.DataFrame(X).copy()
    X["is_smoker"] = (X["smoker"] == "yes").astype(int)
    X["is_obese"] = (X["bmi"] >= 30).astype(int)
    X["smoker_obese"] = X["is_smoker"] * X["is_obese"]
    X["smoker_bmi"] = X["is_smoker"] * X["bmi"]
    X["age_sq"] = X["age"] ** 2
    return X


def risk_segment(X):
    """Business risk segment used for reporting and for prediction intervals."""
    import numpy as np
    X = pd.DataFrame(X)
    smoker = X["smoker"].eq("yes")
    obese = X["bmi"] >= 30
    return np.select(
        [smoker & obese, smoker, obese],
        ["High: smoker & obese", "Elevated: smoker", "Moderate: obese non-smoker"],
        "Standard",
    )
