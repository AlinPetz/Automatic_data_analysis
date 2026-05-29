import pandas as pd


def normalize_columns(df):
    df.columns = [
        str(col).strip().lower().replace(" ", "_")
        for col in df.columns
    ]

    return df


def clean_strings(df, columns):
    for col in columns:
        df[col] = (
            df[col]
            .astype(str)
            .str.upper()
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )

    return df


def classify_weight(weight):
    if pd.isna(weight):
        return "Unknown"

    if weight <= 3.5:
        return "Light Commercial"

    elif weight <= 8:
        return "Medium Light"

    elif weight <= 14:
        return "Medium Heavy"

    return "Heavy"