from pathlib import Path

import pandas as pd

from config.brand_mapping import brand_mapping
from config.body_mapping import body_mapping

from src.load import load_monthly_file
from src.clean import (
    normalize_columns,
    clean_strings,
    classify_weight
)
from src.classify import classify_vehicle
from src.aggregate import make_matrix

from src.download import download_latest_statistics
from src.extract import extract_selected_files

from openpyxl import load_workbook
from openpyxl.chart import PieChart, Reference


# =========================
# DIRECTORIES
# =========================

DATA_DIR = Path("data/selected")
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
AUDIT_DIR = Path("data/audits")
REPORTS_DIR = Path("reports")

DATA_DIR.mkdir(parents=True, exist_ok=True)
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
AUDIT_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# =========================
# DOWNLOAD LATEST DRPCIV DATA
# =========================

download_latest_statistics(
    download_dir=RAW_DIR
)


# =========================
# CLEAN OLD EXTRACTED FILES
# =========================

for old_file in DATA_DIR.glob("*"):
    old_file.unlink()


# =========================
# EXTRACT REQUIRED FILES
# =========================

extract_selected_files(
    rar_dir=RAW_DIR,
    extract_dir=DATA_DIR
)


# =========================
# FIND LATEST EXCEL FILE
# =========================

files = list(DATA_DIR.glob("*Autovehicule_Marfuri*.xlsx"))

if not files:
    raise FileNotFoundError(
        "No Autovehicule_Marfuri Excel files found in data/selected"
    )

latest_file = max(
    files,
    key=lambda x: x.stem.split("_")[0]
)

print("Using:", latest_file.name)


# =========================
# LOAD DATA
# =========================

df = load_monthly_file(latest_file)


# =========================
# CLEAN DATA
# =========================

df = normalize_columns(df)

string_cols = [
    "vehicle_brand",
    "commercial_description",
    "subcategory",
    "category",
    "registration_type"
]

df = clean_strings(df, string_cols)


# =========================
# KEEP ONLY NEW REGISTRATIONS
# =========================

df = df[
    df["registration_type"] == "INSCRIERE VEHICUL NOU"
].copy()


# =========================
# WEIGHT SEGMENTATION
# =========================

df["max_auth_weight"] = (
    pd.to_numeric(df["max_auth_weight"], errors="coerce") / 1000
)

df["Weight_class"] = (
    df["max_auth_weight"]
    .apply(classify_weight)
)


# =========================
# BRAND NORMALIZATION
# =========================

df["Vehicle_brand_clean"] = (
    df["vehicle_brand"]
    .replace(brand_mapping)
)


# =========================
# BODY GROUPING
# =========================

df["Subcategory_group"] = (
    df["subcategory"]
    .map(body_mapping)
    .fillna("Altele")
)


# =========================
# PLATFORM CLASSIFICATION
# =========================

classified = df.apply(classify_vehicle, axis=1)

df[["vehicle_platform_type", "classification_reason"]] = (
    pd.DataFrame(classified.tolist(), index=df.index)
)


# =========================
# AUDITS
# =========================

unknowns = df[
    df["vehicle_platform_type"] == "UNKNOWN"
]

audit_file = (
    AUDIT_DIR /
    f"unknown_platforms_{df['report_year'].iloc[0]}_{df['report_month'].iloc[0]:02d}.xlsx"
)

unknowns.to_excel(
    audit_file,
    index=False
)

print("Audit saved:", audit_file)


# =========================
# FINAL TRUCK MARKET
# =========================

df_truck_market = df[
    df["vehicle_platform_type"].isin(["CHASSIS", "TRUCK"])
].copy()


# =========================
# HARD REMOVE ANY REMAINING FURGONS
# =========================

before_rows = len(df_truck_market)

df_truck_market = df_truck_market[
    ~df_truck_market["subcategory"]
    .astype(str)
    .str.upper()
    .str.contains("FURGON", na=False)
].copy()

after_rows = len(df_truck_market)

print(f"Removed remaining furgons: {before_rows - after_rows}")


# =========================
# SAVE CLEAN PARQUET
# =========================

output_file = (
    PROCESSED_DIR /
    f"truck_market_{df['report_year'].iloc[0]}_{df['report_month'].iloc[0]:02d}.parquet"
)

df_truck_market.to_parquet(output_file, index=False)

print("Saved parquet:", output_file)


# =========================
# REPORT EXPORT
# =========================

report_file = (
    REPORTS_DIR /
    f"body_type_x_brand_tables_{df['report_year'].iloc[0]}_{df['report_month'].iloc[0]:02d}.xlsx"
)

segment_order = [
    "Light Commercial",
    "Medium Light",
    "Medium Heavy",
    "Heavy"
]


# =========================
# EXPORT TABLES
# =========================

with pd.ExcelWriter(report_file, engine="openpyxl") as writer:

    for segment in segment_order:

        df_segment = df_truck_market[
            df_truck_market["Weight_class"] == segment
        ].copy()

        if df_segment.empty:
            continue

        matrix = make_matrix(
            df_segment,
            "Subcategory_group",
            "Vehicle_brand_clean"
        )

#        sheet_name = segment[:31]
#
#       matrix.to_excel(
#            writer,
#            sheet_name=sheet_name
#        )
# =========================
# BODY × BRAND
# =========================

        body_sheet = f"{segment[:20]} - Body"

        matrix.to_excel(
            writer,
            sheet_name=body_sheet
        )


# =========================
# COUNTY × BRAND
# =========================

        county_matrix = make_matrix(
            df_segment,
            "county",
            "Vehicle_brand_clean"
        )

        county_sheet = f"{segment[:20]} - County"

        county_matrix.to_excel(
            writer,
            sheet_name=county_sheet
        )

# =========================
# ADD PIE CHARTS
# =========================

wb = load_workbook(report_file)

for sheet_name in wb.sheetnames:

    ws = wb[sheet_name]

    max_col = ws.max_column
    max_row = ws.max_row

    pie = PieChart()

    pie.title = f"{sheet_name} - Body Type Share"

    data = Reference(
        ws,
        min_col=max_col,
        min_row=2,
        max_row=max_row - 1
    )

    labels = Reference(
        ws,
        min_col=1,
        min_row=2,
        max_row=max_row - 1
    )

    pie.add_data(data, titles_from_data=False)
    pie.set_categories(labels)

    # CHART SIZE
    pie.height = 14
    pie.width = 28

    # LEGEND RIGHT
    pie.legend.position = "r"

    # POSITION BELOW TABLE
    chart_position = f"A{max_row + 4}"

    ws.add_chart(pie, chart_position)


wb.save(report_file)

print("Excel report saved:", report_file)


# =========================
# FINAL SUMMARY
# =========================

print("\nPipeline completed successfully.")
print("Processed rows:", len(df_truck_market))
print("Output parquet:", output_file)
print("Output report:", report_file)