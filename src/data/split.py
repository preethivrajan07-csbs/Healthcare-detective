"""Train/validation/test splitting."""
from typing import Tuple

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import RANDOM_SEED, TEST_SIZE, VAL_SIZE


def split_data(
    X: pd.DataFrame,
    y: pd.Series,
    test_size: float = TEST_SIZE,
    val_size: float = VAL_SIZE,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, pd.Series]:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=RANDOM_SEED, stratify=y,
    )
    val_ratio = val_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train, test_size=val_ratio, random_state=RANDOM_SEED, stratify=y_train,
    )
    return X_train, X_val, X_test, y_train, y_val, y_test
