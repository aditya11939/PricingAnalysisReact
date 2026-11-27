import numpy as np
import pandas as pd


# ============================================================
# REQUIRED CALCULATION INPUTS
# ============================================================

REQUIRED_CALCULATION_COLUMNS = [
    "Baseline Revenue",
    "Baseline Volume",
    "Baseline ASP",
    "Baseline Unit Cost",
    "Scenario Volume",
    "Scenario ASP",
    "Scenario Unit Cost",
]


NONNEGATIVE_COLUMNS = [
    "Baseline Volume",
    "Baseline Unit Cost",
    "Scenario Volume",
    "Scenario Unit Cost",
]


# ============================================================
# INPUT VALIDATION
# ============================================================

def validate_calculation_input(
    scenario_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Validate and normalize all fields required by
    the deterministic pricing calculation engine.

    A validated copy is returned so the function
    does not modify the DataFrame supplied by the caller.
    """

    if not isinstance(
        scenario_df,
        pd.DataFrame,
    ):
        raise TypeError(
            "scenario_df must be a Pandas DataFrame."
        )

    if scenario_df.empty:
        raise ValueError(
            "At least one scenario row is required."
        )

    validated_df = scenario_df.copy()

    missing_columns = [
        column
        for column
        in REQUIRED_CALCULATION_COLUMNS
        if column
        not in validated_df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing calculation columns: "
            + ", ".join(missing_columns)
        )

    for column in (
        REQUIRED_CALCULATION_COLUMNS
    ):
        validated_df[column] = (
            pd.to_numeric(
                validated_df[column],
                errors="coerce",
            )
        )

        if (
            validated_df[column]
            .isna()
            .any()
        ):
            raise ValueError(
                f"{column} contains "
                "nonnumeric or missing values."
            )

        if not np.isfinite(
            validated_df[column]
        ).all():
            raise ValueError(
                f"{column} contains "
                "infinite values."
            )

    # Revenue and ASP are not forced nonnegative here.
    # The current source workbook contains some negative
    # planning values. Volume and Unit Cost, however,
    # cannot be negative.
    for column in NONNEGATIVE_COLUMNS:
        if (
            validated_df[column]
            < 0
        ).any():
            raise ValueError(
                f"{column} cannot be negative."
            )

    return validated_df


# ============================================================
# DETERMINISTIC FINANCIAL CALCULATIONS
# ============================================================

def calculate_scenario(
    scenario_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculate baseline and scenario financial results.

    Authoritative formulas:

    Baseline COGS
    = Baseline Volume x Baseline Unit Cost

    Scenario Revenue
    = Scenario Volume x Scenario ASP

    Scenario COGS
    = Scenario Volume x Scenario Unit Cost

    Baseline Product Margin
    = Baseline Revenue - Baseline COGS

    Scenario Product Margin
    = Scenario Revenue - Scenario COGS
    """

    results_df = (
        validate_calculation_input(
            scenario_df
        )
    )

    results_df["Baseline COGS"] = (
        results_df["Baseline Volume"]
        * results_df["Baseline Unit Cost"]
    )

    results_df["Scenario Revenue"] = (
        results_df["Scenario Volume"]
        * results_df["Scenario ASP"]
    )

    results_df["Scenario COGS"] = (
        results_df["Scenario Volume"]
        * results_df["Scenario Unit Cost"]
    )

    results_df[
        "Baseline Product Margin"
    ] = (
        results_df["Baseline Revenue"]
        - results_df["Baseline COGS"]
    )

    results_df[
        "Scenario Product Margin"
    ] = (
        results_df["Scenario Revenue"]
        - results_df["Scenario COGS"]
    )

    results_df["Revenue Change"] = (
        results_df["Scenario Revenue"]
        - results_df["Baseline Revenue"]
    )

    results_df["Volume Change"] = (
        results_df["Scenario Volume"]
        - results_df["Baseline Volume"]
    )

    results_df["ASP Change"] = (
        results_df["Scenario ASP"]
        - results_df["Baseline ASP"]
    )

    results_df["COGS Change"] = (
        results_df["Scenario COGS"]
        - results_df["Baseline COGS"]
    )

    results_df["Unit Cost Change"] = (
        results_df["Scenario Unit Cost"]
        - results_df["Baseline Unit Cost"]
    )

    results_df["Margin Change"] = (
        results_df[
            "Scenario Product Margin"
        ]
        - results_df[
            "Baseline Product Margin"
        ]
    )

    results_df["Baseline Margin %"] = (
        np.where(
            results_df[
                "Baseline Revenue"
            ]
            != 0,
            (
                results_df[
                    "Baseline Product Margin"
                ]
                / results_df[
                    "Baseline Revenue"
                ]
            ),
            0.0,
        )
    )

    results_df["Scenario Margin %"] = (
        np.where(
            results_df[
                "Scenario Revenue"
            ]
            != 0,
            (
                results_df[
                    "Scenario Product Margin"
                ]
                / results_df[
                    "Scenario Revenue"
                ]
            ),
            0.0,
        )
    )

    results_df["Margin % Change"] = (
        results_df["Scenario Margin %"]
        - results_df["Baseline Margin %"]
    )

    return results_df


# ============================================================
# WEIGHTED AVERAGES
# ============================================================

def weighted_average(
    values: pd.Series,
    weights: pd.Series,
) -> float:
    """
    Return a safe weighted average.

    ASP and Unit Cost should be weighted by volume.
    """

    numeric_values = pd.to_numeric(
        values,
        errors="coerce",
    )

    numeric_weights = pd.to_numeric(
        weights,
        errors="coerce",
    )

    valid_mask = (
        numeric_values.notna()
        & numeric_weights.notna()
        & np.isfinite(numeric_values)
        & np.isfinite(numeric_weights)
    )

    valid_values = numeric_values[
        valid_mask
    ]

    valid_weights = numeric_weights[
        valid_mask
    ]

    total_weight = float(
        valid_weights.sum()
    )

    if total_weight == 0:
        return 0.0

    weighted_total = float(
        (
            valid_values
            * valid_weights
        ).sum()
    )

    return (
        weighted_total
        / total_weight
    )


# ============================================================
# P&L HELPERS
# ============================================================

def safe_variance_percent(
    baseline: float,
    scenario: float,
) -> float:
    """
    Return variance percentage without
    producing Infinity or NaN.
    """

    if baseline == 0:
        return 0.0

    return (
        scenario - baseline
    ) / baseline


def build_pnl_summary(
    results_df: pd.DataFrame,
) -> list[dict[str, float | str]]:
    """
    Create the vertical P&L returned by Flask.

    Output metrics:
    - Volume
    - Revenue
    - ASP
    - COGS
    - Unit Cost
    - Product Margin
    - Product Margin %
    """

    if not isinstance(
        results_df,
        pd.DataFrame,
    ):
        raise TypeError(
            "results_df must be a Pandas DataFrame."
        )

    if results_df.empty:
        raise ValueError(
            "At least one calculated row is required."
        )

    required_result_columns = [
        "Baseline Revenue",
        "Baseline Volume",
        "Baseline ASP",
        "Baseline Unit Cost",
        "Baseline COGS",
        "Baseline Product Margin",
        "Scenario Revenue",
        "Scenario Volume",
        "Scenario ASP",
        "Scenario Unit Cost",
        "Scenario COGS",
        "Scenario Product Margin",
    ]

    missing_columns = [
        column
        for column
        in required_result_columns
        if column
        not in results_df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Calculated results are missing "
            "P&L columns: "
            + ", ".join(missing_columns)
        )

    baseline_volume = float(
        results_df[
            "Baseline Volume"
        ].sum()
    )

    scenario_volume = float(
        results_df[
            "Scenario Volume"
        ].sum()
    )

    baseline_revenue = float(
        results_df[
            "Baseline Revenue"
        ].sum()
    )

    scenario_revenue = float(
        results_df[
            "Scenario Revenue"
        ].sum()
    )

    baseline_cogs = float(
        results_df[
            "Baseline COGS"
        ].sum()
    )

    scenario_cogs = float(
        results_df[
            "Scenario COGS"
        ].sum()
    )

    baseline_margin = float(
        results_df[
            "Baseline Product Margin"
        ].sum()
    )

    scenario_margin = float(
        results_df[
            "Scenario Product Margin"
        ].sum()
    )

    baseline_asp = weighted_average(
        results_df[
            "Baseline ASP"
        ],
        results_df[
            "Baseline Volume"
        ],
    )

    scenario_asp = weighted_average(
        results_df[
            "Scenario ASP"
        ],
        results_df[
            "Scenario Volume"
        ],
    )

    baseline_unit_cost = (
        weighted_average(
            results_df[
                "Baseline Unit Cost"
            ],
            results_df[
                "Baseline Volume"
            ],
        )
    )

    scenario_unit_cost = (
        weighted_average(
            results_df[
                "Scenario Unit Cost"
            ],
            results_df[
                "Scenario Volume"
            ],
        )
    )

    baseline_margin_percent = (
        baseline_margin
        / baseline_revenue
        if baseline_revenue != 0
        else 0.0
    )

    scenario_margin_percent = (
        scenario_margin
        / scenario_revenue
        if scenario_revenue != 0
        else 0.0
    )

    metric_values = [
        (
            "Volume",
            baseline_volume,
            scenario_volume,
        ),
        (
            "Revenue",
            baseline_revenue,
            scenario_revenue,
        ),
        (
            "ASP",
            baseline_asp,
            scenario_asp,
        ),
        (
            "COGS",
            baseline_cogs,
            scenario_cogs,
        ),
        (
            "Unit Cost",
            baseline_unit_cost,
            scenario_unit_cost,
        ),
        (
            "Product Margin",
            baseline_margin,
            scenario_margin,
        ),
        (
            "Product Margin %",
            baseline_margin_percent,
            scenario_margin_percent,
        ),
    ]

    pnl_rows: list[
        dict[str, float | str]
    ] = []

    for (
        metric,
        baseline,
        scenario,
    ) in metric_values:
        variance = (
            scenario
            - baseline
        )

        variance_percent = (
            safe_variance_percent(
                baseline=baseline,
                scenario=scenario,
            )
        )

        pnl_rows.append(
            {
                "metric": metric,
                "baseline": float(
                    baseline
                ),
                "scenario": float(
                    scenario
                ),
                "variance": float(
                    variance
                ),
                "variancePercent": float(
                    variance_percent
                ),
            }
        )

    return pnl_rows