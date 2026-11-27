from flask import (
    Blueprint,
    jsonify,
)

from backend.services.data_service import (
    EXPECTED_PERIODS,
    fetch_pricing_data,
)


filter_blueprint = Blueprint(
    "filters",
    __name__,
)


def unique_values(
    pricing_df,
    column,
):
    """
    Return sorted, nonblank unique values.
    """

    return sorted(
        value
        for value in (
            pricing_df[column]
            .dropna()
            .astype(str)
            .str.strip()
            .unique()
            .tolist()
        )
        if value
    )


@filter_blueprint.get(
    "/api/filters"
)
def get_filters():
    """
    Return values used by React filters.
    """

    pricing_df = fetch_pricing_data()

    return jsonify(
        {
            "periods":
                EXPECTED_PERIODS,

            "profitCenters":
                unique_values(
                    pricing_df,
                    "Profit Center Name",
                ),

            "cpuFamilies":
                unique_values(
                    pricing_df,
                    "Marketing Code Name",
                ),

            "coreGroups":
                unique_values(
                    pricing_df,
                    "Functional Core Group Code",
                ),

            "snopProducts":
                unique_values(
                    pricing_df,
                    "SnOP Supply Product Code",
                ),

            "brands":
                unique_values(
                    pricing_df,
                    "Brand Level Grouping",
                ),

            "priceSegments":
                unique_values(
                    pricing_df,
                    "Price Segment Name",
                ),

            "productNumbers":
                unique_values(
                    pricing_df,
                    "Product Number",
                ),
        }
    )