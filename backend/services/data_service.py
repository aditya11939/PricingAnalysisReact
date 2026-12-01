import json
import os

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


# ============================================================
# PROJECT AND SOURCE CONFIGURATION
# ============================================================

PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parents[2]
)


DEFAULT_EXCEL_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "IT REvenue Cube - Final SPOR'26.xlsx"
)

SAMPLE_FILE = (
    PROJECT_ROOT
    / "data"
    / "sample"
    / "pricing_sample.json"
)


DATA_SOURCE = os.getenv(
    "DATA_SOURCE",
    "excel",
)

SHEET_NAME = "CCPG -SPOR'26"


DESCRIPTOR_COLUMNS = [
    "Profit Center Name",
    "Marketing Code Name",
    "Functional Core Group Code",
    "SnOP Supply Product Code",
    "Brand Level Grouping",
    "Price Segment Name",
    "Product Number",
]


EXPECTED_PERIODS = [
    "2026Q4",
    "2027Q1",
    "2027Q2",
    "2027Q3",
    "2027Q4",
]


SUPPORTED_FILTERS = {
    "periods": "Period",
    "profitCenters": "Profit Center Name",
    "cpuFamilies": "Marketing Code Name",
    "coreGroups": "Functional Core Group Code",
    "snopProducts": "SnOP Supply Product Code",
    "brands": "Brand Level Grouping",
    "priceSegments": "Price Segment Name",
    "productNumbers": "Product Number",
}


# ============================================================
# EXCEL LOADING
# ============================================================

def load_revenue_cube(
    file_path: Path | str = DEFAULT_EXCEL_FILE,
) -> pd.DataFrame:
    """
    Read the Revenue Cube and return the wide-format
    source table.

    Workbook layout:
    - Quarter labels: Excel row 8
    - Measure labels: Excel row 9
    - Data begins: Excel row 10
    """

    source_path = Path(file_path)

    if not source_path.exists():
        raise FileNotFoundError(
            "Revenue Cube not found at: "
            f"{source_path}"
        )

    raw_df = pd.read_excel(
        source_path,
        sheet_name=SHEET_NAME,
        header=None,
        engine="openpyxl",
    )

    if raw_df.shape[0] < 10:
        raise ValueError(
            "Revenue Cube does not contain "
            "the expected header and data rows."
        )

    if raw_df.shape[1] < 19:
        raise ValueError(
            "Revenue Cube does not contain "
            "the expected 19 columns."
        )

    # Zero-based row 7 = Excel row 8.
    period_labels = (
        raw_df
        .iloc[7, 7:17]
        .tolist()
    )

    # Zero-based row 8 = Excel row 9.
    measure_labels = (
        raw_df
        .iloc[8, 7:17]
        .tolist()
    )

    period_measure_columns = [
        f"{str(period).strip()} "
        f"{str(measure).strip()}"
        for period, measure in zip(
            period_labels,
            measure_labels,
        )
    ]

    expected_columns = (
        DESCRIPTOR_COLUMNS
        + period_measure_columns
        + [
            "Total BU POR Amt",
            "Total BU POR Qty",
        ]
    )

    # Zero-based row 9 = Excel row 10.
    data_df = (
        raw_df
        .iloc[9:, :19]
        .copy()
    )

    data_df.columns = expected_columns

    data_df = data_df[
        data_df["Profit Center Name"]
        .notna()
    ].copy()

    data_df = data_df[
        data_df["Profit Center Name"]
        .astype(str)
        .str.strip()
        .ne("Grand Total")
    ].copy()

    for column in DESCRIPTOR_COLUMNS:
        data_df[column] = (
            data_df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    numeric_columns = (
        period_measure_columns
        + [
            "Total BU POR Amt",
            "Total BU POR Qty",
        ]
    )

    for column in numeric_columns:
        data_df[column] = (
            pd.to_numeric(
                data_df[column],
                errors="coerce",
            )
            .fillna(0.0)
        )

    return data_df.reset_index(
        drop=True
    )


# ============================================================
# LONG-FORM DATASET
# ============================================================

def create_long_dataset(
    wide_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Convert the wide quarterly source into one row
    per product and period.
    """

    period_frames: list[pd.DataFrame] = []

    for period in EXPECTED_PERIODS:
        revenue_column = (
            f"{period} BU POR Amt"
        )

        volume_column = (
            f"{period} BU POR Qty"
        )

        if revenue_column not in wide_df.columns:
            raise ValueError(
                "Missing Revenue Cube field: "
                f"{revenue_column}"
            )

        if volume_column not in wide_df.columns:
            raise ValueError(
                "Missing Revenue Cube field: "
                f"{volume_column}"
            )

        period_df = wide_df[
            DESCRIPTOR_COLUMNS
        ].copy()

        period_df["Period"] = period

        period_df["Baseline Revenue"] = (
            pd.to_numeric(
                wide_df[revenue_column],
                errors="coerce",
            )
            .fillna(0.0)
        )

        period_df["Baseline Volume"] = (
            pd.to_numeric(
                wide_df[volume_column],
                errors="coerce",
            )
            .fillna(0.0)
        )

        period_df["Baseline ASP"] = np.where(
            period_df["Baseline Volume"] != 0,
            (
                period_df["Baseline Revenue"]
                / period_df["Baseline Volume"]
            ),
            0.0,
        )

        # Unit Cost is not supplied by the current
        # Revenue Cube and starts as an analyst input.
        period_df["Baseline Unit Cost"] = 0.0

        period_df["Scenario Volume"] = (
            period_df["Baseline Volume"]
        )

        period_df["Scenario ASP"] = (
            period_df["Baseline ASP"]
        )

        period_df["Scenario Unit Cost"] = (
            period_df["Baseline Unit Cost"]
        )

        period_frames.append(
            period_df
        )

    pricing_df = pd.concat(
        period_frames,
        ignore_index=True,
    )

    return pricing_df.reset_index(
        drop=True
    )


# ============================================================
# FILTERING
# ============================================================

def apply_filters(
    pricing_df: pd.DataFrame,
    filters: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """
    Apply supported frontend filter names.
    Empty filter lists mean no restriction.
    """

    filtered_df = pricing_df.copy()

    if not filters:
        return filtered_df

    unsupported_filters = (
        set(filters.keys())
        - set(SUPPORTED_FILTERS.keys())
    )

    if unsupported_filters:
        raise ValueError(
            "Unsupported pricing filters: "
            + ", ".join(
                sorted(unsupported_filters)
            )
        )

    for filter_name, column_name in (
        SUPPORTED_FILTERS.items()
    ):
        selected_values = filters.get(
            filter_name,
            [],
        )

        if selected_values is None:
            continue

        if not isinstance(
            selected_values,
            (list, tuple, set),
        ):
            selected_values = [
                selected_values
            ]

        normalized_values = [
            str(value).strip()
            for value in selected_values
            if str(value).strip()
        ]

        if not normalized_values:
            continue

        filtered_df = filtered_df[
            filtered_df[column_name]
            .astype(str)
            .str.strip()
            .isin(normalized_values)
        ].copy()

    return filtered_df.reset_index(
        drop=True
    )

def fetch_from_sample(
    filters: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """
    Load synthetic long-form pricing data
    for deployment and user-interface testing.
    """

    if not SAMPLE_FILE.is_file():
        raise FileNotFoundError(
            "Sample pricing data was not found at: "
            f"{SAMPLE_FILE}"
        )

    with SAMPLE_FILE.open(
        "r",
        encoding="utf-8",
    ) as sample_file:
        records = json.load(
            sample_file
        )

    if not isinstance(records, list):
        raise ValueError(
            "Sample pricing data must contain "
            "a JSON array of row objects."
        )

    pricing_df = pd.DataFrame(
        records
    )

    required_columns = [
        "Profit Center Name",
        "Marketing Code Name",
        "Functional Core Group Code",
        "SnOP Supply Product Code",
        "Brand Level Grouping",
        "Price Segment Name",
        "Product Number",
        "Period",
        "Baseline Revenue",
        "Baseline Volume",
        "Baseline ASP",
        "Baseline Unit Cost",
        "Scenario Volume",
        "Scenario ASP",
        "Scenario Unit Cost",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in pricing_df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Sample pricing data is missing columns: "
            + ", ".join(missing_columns)
        )

    numeric_columns = [
        "Baseline Revenue",
        "Baseline Volume",
        "Baseline ASP",
        "Baseline Unit Cost",
        "Scenario Volume",
        "Scenario ASP",
        "Scenario Unit Cost",
    ]

    for column in numeric_columns:
        pricing_df[column] = pd.to_numeric(
            pricing_df[column],
            errors="raise",
        )

    return apply_filters(
        pricing_df,
        filters,
    )
# ============================================================
# SOURCE IMPLEMENTATIONS
# ============================================================

def fetch_from_excel(
    filters: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """
    Current local-development implementation.
    """

    wide_df = load_revenue_cube(
        DEFAULT_EXCEL_FILE
    )

    pricing_df = create_long_dataset(
        wide_df
    )

    return apply_filters(
        pricing_df,
        filters,
    )


def fetch_from_databricks(
    filters: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """
    Future Databricks implementation.
    """

    raise NotImplementedError(
        "Databricks data retrieval "
        "has not been implemented yet."
    )


def fetch_pricing_data(
    filters: dict[str, Any] | None = None,
    source: str | None = None,
) -> pd.DataFrame:
    """
    Retrieve pricing data from the selected
    source and apply frontend filters.
    """

    selected_source = (
        source
        or os.getenv(
            "DATA_SOURCE",
            DATA_SOURCE,
        )
    )

    normalized_source = (
        str(selected_source)
        .strip()
        .lower()
    )

    if normalized_source == "sample":
        return fetch_from_sample(
            filters
        )

    raise ValueError(
        "Unsupported data source: "
        f"{selected_source}"
    )

    if normalized_source == "excel":
        return fetch_from_excel(
            filters
        )

    if normalized_source == "databricks":
        return fetch_from_databricks(
            filters
        )

    raise ValueError(
        "Unsupported data source: "
        f"{selected_source}"
    )