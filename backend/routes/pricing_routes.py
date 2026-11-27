from flask import (
    Blueprint,
    jsonify,
    request,
)

import pandas as pd

from backend.services.data_service import (
    fetch_pricing_data,
)


pricing_blueprint = Blueprint(
    "pricing",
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


@pricing_blueprint.post(
    "/api/pricing/query"
)
def query_pricing():
    """
    Return filtered pricing rows.
    """

    filters = (
        request.get_json(
            silent=True
        )
        or {}
    )

    pricing_df = fetch_pricing_data(
        filters=filters
    )

    return jsonify(
        {
            "rows":
                dataframe_records(
                    pricing_df
                ),

            "rowCount":
                int(len(pricing_df)),
        }
    )