import type {
  PnlRow,
} from "../types/pricing";


interface PnLTableProps {
  rows: PnlRow[];
}


function safeNumber(
  value: number
): number {
  return Number.isFinite(value)
    ? value
    : 0;
}


function formatNumber(
  value: number
): string {
  return safeNumber(value)
    .toLocaleString(
      "en-US",
      {
        minimumFractionDigits: 0,
        maximumFractionDigits: 3,
      }
    );
}


function formatCurrency(
  value: number
): string {
  return safeNumber(value)
    .toLocaleString(
      "en-US",
      {
        style: "currency",
        currency: "USD",
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      }
    );
}


function formatPercentage(
  value: number
): string {
  return safeNumber(value)
    .toLocaleString(
      "en-US",
      {
        style: "percent",
        minimumFractionDigits: 1,
        maximumFractionDigits: 2,
      }
    );
}


function formatMetricValue(
  metric: string,
  value: number
): string {
  if (
    metric === "Product Margin %"
  ) {
    return formatPercentage(value);
  }

  if (metric === "Volume") {
    return formatNumber(value);
  }

  return formatCurrency(value);
}


function varianceClassName(
  value: number
): string {
  if (value < 0) {
    return "pnl-value pnl-value--negative";
  }

  if (value > 0) {
    return "pnl-value pnl-value--positive";
  }

  return "pnl-value";
}


function PnLTable({
  rows,
}: PnLTableProps) {
  return (
    <section className="pnl-card">
      <div className="pnl-card__heading">
        <p className="section-label">
          Financial summary
        </p>

        <h2>
          Scenario P&amp;L
        </h2>

        <p>
          Baseline and scenario results
          calculated by the Flask backend.
        </p>
      </div>

      {rows.length === 0 ? (
        <div className="pnl-empty-state">
          <strong>
            No calculated P&amp;L yet
          </strong>

          <p>
            Load pricing data and select
            Recalculate to generate the
            scenario summary.
          </p>
        </div>
      ) : (
        <div className="pnl-table-wrapper">
          <table className="pnl-table">
            <thead>
              <tr>
                <th>
                  Metric
                </th>

                <th className="numeric-column">
                  Baseline
                </th>

                <th className="numeric-column">
                  Scenario
                </th>

                <th className="numeric-column">
                  Variance
                </th>

                <th className="numeric-column">
                  Variance %
                </th>
              </tr>
            </thead>

            <tbody>
              {rows.map((row) => (
                <tr key={row.metric}>
                  <th scope="row">
                    {row.metric}
                  </th>

                  <td className="numeric-column">
                    {formatMetricValue(
                      row.metric,
                      row.baseline
                    )}
                  </td>

                  <td className="numeric-column">
                    {formatMetricValue(
                      row.metric,
                      row.scenario
                    )}
                  </td>

                  <td
                    className={
                      varianceClassName(
                        row.variance
                      )
                    }
                  >
                    {formatMetricValue(
                      row.metric,
                      row.variance
                    )}
                  </td>

                  <td
                    className={
                      varianceClassName(
                        row.variancePercent
                      )
                    }
                  >
                    {formatPercentage(
                      row.variancePercent
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}


export default PnLTable;