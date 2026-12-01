import type {
  FilterOptions,
  PricingFilters,
} from "../types/pricing";

interface FilterSidebarProps {
  options: FilterOptions;
  filters: PricingFilters;
  loadingFilters: boolean;
  loadingRows: boolean;
  onFilterChange: (
    filterName: keyof PricingFilters,
    value: string
  ) => void;
  onLoadData: () => void;
}

interface FilterFieldProps {
  label: string;
  value: string;
  options: string[];
  disabled?: boolean;
  onChange: (value: string) => void;
}

function FilterField({
  label,
  value,
  options,
  disabled = false,
  onChange,
}: FilterFieldProps) {
  return (
    <label className="filter-field">
      <span className="filter-field__label">
        {label}
      </span>

      <select
        className="filter-field__select"
        value={value}
        disabled={disabled}
        onChange={(event) => {
          onChange(event.target.value);
        }}
      >
        <option value="">
          All
        </option>

        {options.map((option) => (
          <option
            key={option}
            value={option}
          >
            {option}
          </option>
        ))}
      </select>
    </label>
  );
}

function firstSelectedValue(
  values: string[]
): string {
  return values[0] ?? "";
}

function FilterSidebar({
  options,
  filters,
  loadingFilters,
  loadingRows,
  onFilterChange,
  onLoadData,
}: FilterSidebarProps) {
  const controlsDisabled =
    loadingFilters || loadingRows;

  return (
    <aside className="filter-sidebar">
      <div className="filter-sidebar__heading">
        <p className="section-label">
          Data selection
        </p>

        <h2>
          Pricing filters
        </h2>

        <p>
          Select criteria, then load the matching
          product-period rows.
        </p>
      </div>

      {loadingFilters ? (
        <div className="filter-loading">
          Loading filter values...
        </div>
      ) : (
        <div className="filter-list">
          <FilterField
            label="Period"
            value={firstSelectedValue(
              filters.periods
            )}
            options={options.periods}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "periods",
                value
              );
            }}
          />

          <FilterField
            label="CPU Family"
            value={firstSelectedValue(
              filters.cpuFamilies
            )}
            options={options.cpuFamilies}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "cpuFamilies",
                value
              );
            }}
          />

          <FilterField
            label="Product Number"
            value={firstSelectedValue(
              filters.productNumbers
            )}
            options={options.productNumbers}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "productNumbers",
                value
              );
            }}
          />

          <FilterField
            label="Profit Center"
            value={firstSelectedValue(
              filters.profitCenters
            )}
            options={options.profitCenters}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "profitCenters",
                value
              );
            }}
          />

          <FilterField
            label="Core Group"
            value={firstSelectedValue(
              filters.coreGroups
            )}
            options={options.coreGroups}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "coreGroups",
                value
              );
            }}
          />

          <FilterField
            label="Supply Product"
            value={firstSelectedValue(
              filters.snopProducts
            )}
            options={options.snopProducts}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "snopProducts",
                value
              );
            }}
          />

          <FilterField
            label="Brand"
            value={firstSelectedValue(
              filters.brands
            )}
            options={options.brands}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "brands",
                value
              );
            }}
          />

          <FilterField
            label="Price Segment"
            value={firstSelectedValue(
              filters.priceSegments
            )}
            options={options.priceSegments}
            disabled={controlsDisabled}
            onChange={(value) => {
              onFilterChange(
                "priceSegments",
                value
              );
            }}
          />
        </div>
      )}

      <button
        className="primary-button"
        type="button"
        disabled={controlsDisabled}
        onClick={onLoadData}
      >
        {loadingRows
          ? "Loading pricing data..."
          : "Load Pricing Data"}
      </button>
    </aside>
  );
}

export default FilterSidebar;