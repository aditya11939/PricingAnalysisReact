from flask import (
    Blueprint,
    jsonify,
    request,
)

import pandas as pd

from backend.services.calculation_service import (
    build_pnl_summary,
    calculate_scenario,
)

from backend.services.scenario_service import (
    apply_scenario_actions,
    count_affected_rows,
    transfer_volume_keep_mix,
)


scenario_blueprint = Blueprint(
    "scenarios",
    __name__,
)


def dataframe_records(
    data_frame,
):
    """
    Convert DataFrame values to JSON-safe records.
    """

    safe_df = (
        data_frame
        .copy()
        .astype(object)
    )

    safe_df = safe_df.where(
        pd.notna(safe_df),
        None,
    )

    return safe_df.to_dict(
        orient="records"
    )


@scenario_blueprint.post(
    "/api/scenarios/actions/preview"
)
def preview_action():
    """
    Count rows affected by one proposed action.
    """

    payload = (
        request.get_json(
            silent=True
        )
        or {}
    )

    rows = payload.get(
        "rows",
        [],
    )

    action = payload.get(
        "action",
        {},
    )

    if not rows:
        raise ValueError(
            "At least one pricing row "
            "is required."
        )

    scenario_df = pd.DataFrame(
        rows
    )

    affected_rows = (
        count_affected_rows(
            scenario_df,
            action.get(
                "filters",
                {},
            ),
        )
    )

    return jsonify(
        {
            "affectedRows":
                affected_rows,
        }
    )


@scenario_blueprint.post(
    "/api/scenarios/calculate"
)
def calculate():
    """
    Apply ordered actions and calculate
    the scenario P&L.
    """

    payload = (
        request.get_json(
            silent=True
        )
        or {}
    )

    rows = payload.get(
        "rows",
        [],
    )

    actions = payload.get(
        "actions",
        [],
    )

    if not rows:
        raise ValueError(
            "At least one pricing row "
            "is required."
        )

    if not isinstance(actions, list):
        raise ValueError(
            "Actions must be a list."
        )

    scenario_df = pd.DataFrame(
        rows
    )

    affected_rows = sum(
        count_affected_rows(
            scenario_df,
            action.get(
                "filters",
                {},
            ),
        )
        for action in actions
    )

    updated_df = apply_scenario_actions(
        scenario_df,
        actions,
    )

    results_df = calculate_scenario(
        updated_df
    )

    pnl_rows = build_pnl_summary(
        results_df
    )

    return jsonify(
        {
            "rows":
                dataframe_records(
                    results_df
                ),

            "pnl":
                pnl_rows,

            "affectedRows":
                int(affected_rows),
        }
    )


@scenario_blueprint.post(
    "/api/scenarios/volume-transfer"
)
def volume_transfer():
    """
    Transfer family volume and recalculate.
    """

    payload = (
        request.get_json(
            silent=True
        )
        or {}
    )

    rows = payload.get(
        "rows",
        [],
    )

    if not rows:
        raise ValueError(
            "At least one pricing row "
            "is required."
        )

    scenario_df = pd.DataFrame(
        rows
    )

    transferred_df = (
        transfer_volume_keep_mix(
            df=scenario_df,
            source_family=(
                payload.get(
                    "sourceFamily",
                    "",
                )
            ),
            target_family=(
                payload.get(
                    "targetFamily",
                    "",
                )
            ),
            periods=payload.get(
                "periods",
                [],
            ),
            transfer_amount=(
                payload.get(
                    "transferAmount",
                    0,
                )
            ),
        )
    )

    results_df = calculate_scenario(
        transferred_df
    )

    return jsonify(
        {
            "rows":
                dataframe_records(
                    results_df
                ),

            "pnl":
                build_pnl_summary(
                    results_df
                ),
        }
    )