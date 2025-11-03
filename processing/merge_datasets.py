"""Merge datasets from multiple sources."""
from __future__ import annotations

from typing import Iterable

import pandas as pd


def merge_datasets(frames: Iterable[pd.DataFrame]) -> pd.DataFrame:
    """Combine multiple dataframes into a single table."""
    if not frames:
        raise ValueError("frames must contain at least one dataframe")

    return pd.concat(frames, ignore_index=True, copy=False)
