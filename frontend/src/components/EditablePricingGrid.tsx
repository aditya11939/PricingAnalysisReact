import type {
  PricingRow,
} from "../types/pricing";

type EditableField =
  | "Baseline Unit Cost"
  | "Scenario Volume"
  | "Scenario ASP"
  | "Scenario Unit Cost";

interface EditablePricingGridProps {
  rows: PricingRow[];

  onCellChange: (
    rowIndex: number,
    field: EditableField,
    value: number
  ) => void;

  onRecalculate: () => void;

  recalculating: boolean;
}

interface EditableNumberCellProps {
  value: number;

  onChange: (
    value: number
  ) => void;
}

function formatNumber(
  value: number
): string {
  if (!Number.isFinite(value)) {
    return "0";
  }

  return value.toLocaleString(
    undefined,
    {
      maximumFractionDigits: 3,
    }
  );
}

function formatCurrency(
  value: number
): string {
  if (!Number.isFinite(value)) {
    return "$0.00";
  }

  return value.toLocaleString(
    "en-US",
    {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }
  );
}

function EditableNumberCell({
  value,
  onChange,
}: EditableNumberCellProps) {
  return (
    <input
      className="pricing-grid__input"
      type="number"
      step="any"
      value={
        Number.isFinite(value)
          ? value
          : 0
      }
      onChange={(event) => {
        const nextValue =
          Number(
            event.target.value
          );

        onChange(
          Number.isFinite(nextValue)
            ? nextValue
            : 0
        );
      }}
    />
  );
}

function EditablePricingGrid({
  rows,
  onCellChange,
  onRecalculate,
  recalculating,
}: EditablePricingGridProps) {
  if (rows.length === 0) {
    return (
      <section className="pricing-grid-card">
        <h2>
          Pricing workspace
        </h2>

        <p>
          Load pricing data to display
          editable product-period rows.
        </p>
      </section>
    );
  }

  return (
    <section className="pricing-grid-card">
      <div className="pricing-grid-toolbar">
        <div>
          <p className="section-label">
            Scenario workspace
          </p>

          <h2>
            Editable pricing grid
          </h2>

          <p>
            Editing scenario values does
            not modify the baseline values.
          </p>
        </div>

        <button
          className="primary-button pricing-grid-toolbar__button"
          type="button"
          disabled={recalculating}
          onClick={onRecalculate}
        >
          {recalculating
            ? "Recalculating..."
            : "Recalculate"}
        </button>
      </div>

      <div className="pricing-grid-wrapper">
        <table className="pricing-grid">
          <thead>
            <tr>
              <th>
                Profit Center
              </th>

              <th>
                CPU Family
              </th>

              <th>
                Core Group
              </th>

              <th>
                Supply Product
              </th>

              <th>
                Brand
              </th>

              <th>
                Price Segment
              </th>

              <th>
                Product Number
              </th>

              <th>
                Period
              </th>

              <th className="numeric-column">
                Baseline Revenue
              </th>

              <th className="numeric-column">
                Baseline Volume
              </th>

              <th className="numeric-column">
                Baseline ASP
              </th>

              <th className="numeric-column editable-heading">
                Baseline Unit Cost
              </th>

              <th className="numeric-column editable-heading">
                Scenario Volume
              </th>

              <th className="numeric-column editable-heading">
                Scenario ASP
              </th>

              <th className="numeric-column editable-heading">
                Scenario Unit Cost
              </th>

              <th className="numeric-column">
                Scenario Revenue
              </th>

              <th className="numeric-column">
                Scenario COGS
              </th>

              <th className="numeric-column">
                Scenario Margin
              </th>
            </tr>
          </thead>

          <tbody>
            {rows.map(
              (row, rowIndex) => (
                <tr
                  key={
                    `${row["Product Number"]}-`
                    + `${row.Period}-`
                    + `${rowIndex}`
                  }
                >
                  <td>
                    {
                      row[
                        "Profit Center Name"
                      ]
                    }
                  </td>

                  <td>
                    {
                      row[
                        "Marketing Code Name"
                      ]
                    }
                  </td>

                  <td>
                    {
                      row[
                        "Functional Core Group Code"
                      ]
                    }
                  </td>

                  <td>
                    {
                      row[
                        "SnOP Supply Product Code"
                      ]
                    }
                  </td>

                  <td>
                    {
                      row[
                        "Brand Level Grouping"
                      ]
                    }
                  </td>

                  <td>
                    {
                      row[
                        "Price Segment Name"
                      ]
                    }
                  </td>

                  <td>
                    {
                      row[
                        "Product Number"
                      ]
                    }
                  </td>

                  <td>
                    {row.Period}
                  </td>

                  <td className="numeric-column">
                    {formatCurrency(
                      row[
                        "Baseline Revenue"
                      ]
                    )}
                  </td>

                  <td className="numeric-column">
                    {formatNumber(
                      row[
                        "Baseline Volume"
                      ]
                    )}
                  </td>

                  <td className="numeric-column">
                    {formatCurrency(
                      row[
                        "Baseline ASP"
                      ]
                    )}
                  </td>

                  <td className="numeric-column editable-cell">
                    <EditableNumberCell
                      value={
                        row[
                          "Baseline Unit Cost"
                        ]
                      }
                      onChange={(value) => {
                        onCellChange(
                          rowIndex,
                          "Baseline Unit Cost",
                          value
                        );
                      }}
                    />
                  </td>

                  <td className="numeric-column editable-cell">
                    <EditableNumberCell
                      value={
                        row[
                          "Scenario Volume"
                        ]
                      }
                      onChange={(value) => {
                        onCellChange(
                          rowIndex,
                          "Scenario Volume",
                          value
                        );
                      }}
                    />
                  </td>

                  <td className="numeric-column editable-cell">
                    <EditableNumberCell
                      value={
                        row[
                          "Scenario ASP"
                        ]
                      }
                      onChange={(value) => {
                        onCellChange(
                          rowIndex,
                          "Scenario ASP",
                          value
                        );
                      }}
                    />
                  </td>

                  <td className="numeric-column editable-cell">
                    <EditableNumberCell
                      value={
                        row[
                          "Scenario Unit Cost"
                        ]
                      }
                      onChange={(value) => {
                        onCellChange(
                          rowIndex,
                          "Scenario Unit Cost",
                          value
                        );
                      }}
                    />
                  </td>

                  <td className="numeric-column">
                    {formatCurrency(
                      row[
                        "Scenario Revenue"
                      ] ?? 0
                    )}
                  </td>

                  <td className="numeric-column">
                    {formatCurrency(
                      row[
                        "Scenario COGS"
                      ] ?? 0
                    )}
                  </td>

                  <td className="numeric-column">
                    {formatCurrency(
                      row[
                        "Scenario Product Margin"
                      ] ?? 0
                    )}
                  </td>
                </tr>
              )
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default EditablePricingGrid;