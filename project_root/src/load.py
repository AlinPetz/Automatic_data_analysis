import pandas as pd
import re
from pathlib import Path


def load_monthly_file(file_path):
    match = re.search(r"(\d{4})(\d{2})", file_path.stem)

    report_year = int(match.group(1))
    report_month = int(match.group(2))

    df_raw = pd.read_excel(file_path, sheet_name=2, header=None)

    header_row = 6

    df = df_raw.iloc[header_row + 1:].copy()
    df.columns = df_raw.iloc[header_row]

    df = df.reset_index(drop=True)

    df["report_year"] = report_year
    df["report_month"] = report_month

    return df