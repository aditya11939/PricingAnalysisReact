from typing import Any

import pandas as pd


VALID_FIELDS = {
    "Scenario Volume",
    "Scenario ASP",
    "Scenario Unit Cost",
}


VALID_CHANGE_TYPES = {
    "Percentage",
    "Add Value",
    "Set Value",
}


def create_action_mask(
    df: pd.DataFrame,
    filters: dict[str, Any] | None,
) -> pd.Series:
    """
    Return a Boolean mask for rows matching
    every supplied scenario filter.
    """

    mask = pd.Series(
        True,
        index=df.index,
        dtype=bool,
    )

    if not filters:
        return mask

    for (
        column,
        selected_values,
    ) in filters.items():
        if column not in df.columns:
            raise ValueError(
                "Unknown scenario filter "
                f"column: {column}"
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

        mask = (
            mask
            & df[column]
            .astype(str)
            .str.strip()
            .isin(normalized_values)
        )

    return mask


def count_affected_rows(
    df: pd.DataFrame,
    filters: dict[str, Any] | None,
) -> int:
    """
    Count rows matching action filters.
    """

    return int(
        create_action_mask(
            df,
            filters,
        ).sum()
    )


def apply_scenario_action(
    df: pd.DataFrame,
    action: dict[str, Any],
) -> pd.DataFrame:
    """
    Apply one action to matching rows.
    """

    updated_df = df.copy()

    field = action.get("field")

    change_type = action.get(
        "change_type"
    )

    filters = action.get(
        "filters",
        {},
    )

    if field not in VALID_FIELDS:
        raise ValueError(
            f"Unsupported field: {field}"
        )

    if (
        change_type
        not in VALID_CHANGE_TYPES
    ):
        raise ValueError(
            "Unsupported change type: "
            f"{change_type}"
        )

    try:
        value = float(
            action.get("value")
        )

    except (TypeError, ValueError) as error:
        raise ValueError(
            "Action value must be numeric."
        ) from error

    updated_df[field] = (
        pd.to_numeric(
            updated_df[field],
            errors="coerce",
        )
    )

    if updated_df[field].isna().any():
        raise ValueError(
            f"{field} contains "
            "nonnumeric values."
        )

    mask = create_action_mask(
        updated_df,
        filters,
    )

    if not mask.any():
        return updated_df

    if change_type == "Percentage":
        updated_df.loc[
            mask,
            field,
        ] = (
            updated_df.loc[
                mask,
                field,
            ]
            * (
                1.0
                + value / 100.0
            )
        )

    elif change_type == "Add Value":
        updated_df.loc[
            mask,
            field,
        ] = (
            updated_df.loc[
                mask,
                field,
            ]
            + value
        )

    elif change_type == "Set Value":
        updated_df.loc[
            mask,
            field,
        ] = value

    # Volume and Unit Cost cannot be negative.
    if field in {
        "Scenario Volume",
        "Scenario Unit Cost",
    }:
        if (
            updated_df.loc[
                mask,
                field,
            ]
            < 0
        ).any():
            raise ValueError(
                "The action creates negative "
                f"values in {field}."
            )

    return updated_df


def apply_scenario_actions(
    df: pd.DataFrame,
    actions: list[dict[str, Any]],
) -> pd.DataFrame:
    """
    Apply actions sequentially in queue order.
    """

    updated_df = df.copy()

    for action in actions:
        updated_df = apply_scenario_action(
            updated_df,
            action,
        )

    return updated_df


def transfer_volume_keep_mix(
    df: pd.DataFrame,
    source_family: str,
    target_family: str,
    periods: list[str],
    transfer_amount: float,
) -> pd.DataFrame:
    """
    Transfer Scenario Volume between families
    while preserving existing SKU proportions.
    """

    updated_df = df.copy()

    source_family = str(
        source_family
    ).strip()

    target_family = str(
        target_family
    ).strip()

    if not source_family:
        raise ValueError(
            "Source family is required."
        )

    if not target_family:
        raise ValueError(
            "Target family is required."
        )

    if source_family == target_family:
        raise ValueError(
            "Source and target families "
            "must be different."
        )

    if not periods:
        raise ValueError(
            "Select at least one period."
        )

    try:
        transfer_amount = float(
            transfer_amount
        )

    except (TypeError, ValueError) as error:
        raise ValueError(
            "Transfer amount must be numeric."
        ) from error

    if transfer_amount <= 0:
        raise ValueError(
            "Transfer amount must be "
            "greater than zero."
        )

    updated_df["Scenario Volume"] = (
        pd.to_numeric(
            updated_df[
                "Scenario Volume"
            ],
            errors="coerce",
        )
    )

    if (
        updated_df[
            "Scenario Volume"
        ]
        .isna()
        .any()
    ):
        raise ValueError(
            "Scenario Volume contains "
            "nonnumeric values."
        )

    family_values = (
        updated_df[
            "Marketing Code Name"
        ]
        .astype(str)
        .str.strip()
    )

    source_mask = (
        family_values.eq(
            source_family
        )
        & updated_df[
            "Period"
        ]
        .isin(periods)
    )

    target_mask = (
        family_values.eq(
            target_family
        )
        & updated_df[
            "Period"
        ]
        .isin(periods)
    )

    if not source_mask.any():
        raise ValueError(
            "No source-family rows match "
            "the selected periods."
        )

    if not target_mask.any():
        raise ValueError(
            "No target-family rows match "
            "the selected periods."
        )

    source_total = float(
        updated_df.loc[
            source_mask,
            "Scenario Volume",
        ].sum()
    )

    target_total = float(
        updated_df.loc[
            target_mask,
            "Scenario Volume",
        ].sum()
    )

    if source_total <= 0:
        raise ValueError(
            "Source family has no "
            "positive volume."
        )

    if target_total <= 0:
        raise ValueError(
            "Target family has no "
            "positive volume."
        )

    if transfer_amount > source_total:
        raise ValueError(
            "Transfer amount exceeds "
            "available source volume."
        )

    source_mix = (
        updated_df.loc[
            source_mask,
            "Scenario Volume",
        ]
        / source_total
    )

    target_mix = (
        updated_df.loc[
            target_mask,
            "Scenario Volume",
        ]
        / target_total
    )

    updated_df.loc[
        source_mask,
        "Scenario Volume",
    ] = (
        updated_df.loc[
            source_mask,
            "Scenario Volume",
        ]
        - (
            source_mix
            * transfer_amount
        )
    )

    updated_df.loc[
        target_mask,
        "Scenario Volume",
    ] = (
        updated_df.loc[
            target_mask,
            "Scenario Volume",
        ]
        + (
            target_mix
            * transfer_amount
        )
    )

    return updated_df