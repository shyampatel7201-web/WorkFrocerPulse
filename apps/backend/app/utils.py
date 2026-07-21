from datetime import date, datetime

import pandas as pd


def _clean_value(value):
    if value is None:
        return None
    if isinstance(value, float) and pd.isna(value):
        return None
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, (bool, int, float, str)):
        return value
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    return value


def dataframe_to_records(df: pd.DataFrame, columns: list[str] | None = None) -> list[dict]:
    """Converts a DataFrame to a list of JSON-safe dicts: NaN/NaT -> None,
    Timestamp/date -> ISO strings. Used at the API boundary only — the
    pipeline and aggregation modules keep working with native pandas
    types."""
    view = df[columns] if columns else df
    records = view.to_dict(orient="records")
    return [{k: _clean_value(v) for k, v in record.items()} for record in records]