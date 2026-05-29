DRPCIV Commercial Vehicle Intelligence Pipeline
Overview

This project automates the extraction, processing, classification, and analysis of Romanian DRPCIV/DGPCI vehicle registration statistics, with a focus on freight and commercial vehicles.

The pipeline downloads the latest monthly registration statistics, extracts the required datasets, cleans and normalizes the data, classifies vehicles into meaningful commercial segments, and generates management-ready reports.

The primary objective is to support commercial vehicle market intelligence, dealer network development, competitor analysis, and strategic planning for truck and chassis-based vehicle manufacturers and importers.

Main Features
Automated Data Collection
Automatically downloads the latest DRPCIV registration statistics
Identifies the newest monthly registration report
Downloads the corresponding archive file
Fully automated using Selenium
Automated File Extraction
Uses 7-Zip for extraction
Automatically identifies and extracts:
Autovehicule_Marfuri
Vehicule_Speciale
No manual intervention required
Data Cleaning & Normalization
Column standardization
Brand normalization
Body type grouping
Weight segmentation
Registration filtering

Only:

INSCRIERE VEHICUL NOU

records are analyzed.

Vehicle Classification Engine

Each vehicle is classified into one of the following categories:

TRUCK
CHASSIS
VAN
PICKUP
UNKNOWN

Classification uses:

vehicle category
commercial description
platform naming conventions
body codes
subcategory logic

rather than relying solely on DRPCIV body descriptions.

Truck Market Definition

The final market dataset includes:

TRUCK
CHASSIS

The following are excluded:

FURGON
VAN
PICKUP
N1G
UNKNOWN

This creates a more accurate representation of the bodybuilder and commercial truck market.

Weight Segmentation

Vehicles are segmented into:

Segment	Weight Range
Light Commercial	≤ 3.5 t
Medium Light	3.5 - 8 t
Medium Heavy	8 - 14 t
Heavy	> 14 t
Folder Structure
project_root/

│
├── data/
│   ├── raw/
│   ├── selected/
│   ├── processed/
│   └── audits/
│
├── reports/
│
├── config/
│   ├── brand_mapping.py
│   ├── body_mapping.py
│   └── platform_rules.py
│
├── src/
│   ├── download.py
│   ├── extract.py
│   ├── load.py
│   ├── clean.py
│   ├── classify.py
│   └── aggregate.py
│
├── main.py
│
└── README.md
Workflow

The pipeline executes the following steps:

DOWNLOAD
    ↓
EXTRACT
    ↓
LOAD
    ↓
CLEAN
    ↓
NORMALIZE
    ↓
CLASSIFY
    ↓
FILTER
    ↓
EXPORT
    ↓
REPORT
Generated Outputs
Processed Dataset
data/processed/

truck_market_YYYY_MM.parquet

Contains the final filtered truck market dataset.

Audit Files
data/audits/

unknown_platforms_YYYY_MM.xlsx

Contains records that could not be confidently classified.

These files should be reviewed monthly.

Executive Reports
reports/

body_type_x_brand_tables_YYYY_MM.xlsx

Contains:

Body Type × Brand

Split by:

Light Commercial
Medium Light
Medium Heavy
Heavy
County × Brand

Split by:

Light Commercial
Medium Light
Medium Heavy
Heavy

Each sheet also contains a pie chart visualization.

Configuration Files
Brand Mapping
config/brand_mapping.py

Used for:

dealer name normalization
brand consolidation
spelling corrections

Example:

"MERCEDES BENZ TERMOPORT": "MERCEDES-BENZ"
Body Mapping
config/body_mapping.py

Used to group DRPCIV body codes into business-friendly categories.

Example:

"BA10 BASCULANTA": "Basculanta"
Platform Rules
config/platform_rules.py

Contains:

pickup patterns
van patterns
truck patterns
chassis-capable platforms

Used by the classification engine.

Installation

Create or activate your Python environment.

Install required packages:

pip install pandas
pip install openpyxl
pip install pyarrow
pip install selenium
pip install webdriver-manager

Install:

7-Zip

and ensure:

C:\Program Files\7-Zip\7z.exe

exists.

Running the Pipeline

From the project root:

python main.py

The pipeline will:

Download latest DRPCIV statistics
Extract required files
Process data
Classify vehicles
Build truck market dataset
Generate reports
Current Strategic Focus

The project currently supports:

Commercial vehicle market intelligence
Competitor monitoring
Dealer network planning
Regional market analysis
Bodybuilder ecosystem analysis
Segment-level market share evaluation
Future Improvements

Planned enhancements:

Monthly cumulative database
Market share trend analysis
County opportunity scoring
Dealer white-space analysis
Bodybuilder ecosystem analysis
Platform-level competitive analysis
Power BI integration
Automated PowerPoint reporting
Forecasting models
Dashboard deployment
Author

Alin Petz

Commercial Vehicle Market Intelligence & Analytics

Romania

License

Internal Business Use Only.
