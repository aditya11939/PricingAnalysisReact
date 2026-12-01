import {
  useEffect,
  useMemo,
  useState,
} from "react";

import {
  calculateScenario,
  getFilters,
  getHealth,
  queryPricing,
} from "./api/pricingApi";

import AppHeader from "./components/AppHeader";
import EditablePricingGrid from "./components/EditablePricingGrid";
import FilterSidebar from "./components/FilterSidebar";
import PnLTable from "./components/PnLTable";

import type {
  FilterOptions,
  PnlRow,
  PricingFilters,
  PricingRow,
} from "./types/pricing";

import type {
  ScenarioAction,
} from "./types/scenario";

import "./App.css";


type EditablePricingField =
  | "Baseline Unit Cost"
  | "Scenario Volume"
  | "Scenario ASP"
  | "Scenario Unit Cost";


interface ScenarioHistoryEntry {
  id: string;
  timestamp: string;

  source:
    | "system"
    | "grid";

  description: string;
  affectedRows: number;
}


interface Scenario {
  id: string;
  name: string;
  rows: PricingRow[];
  actions: ScenarioAction[];
  history: ScenarioHistoryEntry[];
}


const EMPTY_FILTER_OPTIONS: FilterOptions = {
  periods: [],
  profitCenters: [],
  cpuFamilies: [],
  coreGroups: [],
  snopProducts: [],
  brands: [],
  priceSegments: [],
  productNumbers: [],
};


const INITIAL_FILTERS: PricingFilters = {
  periods: [],
  profitCenters: [],
  cpuFamilies: [],
  coreGroups: [],
  snopProducts: [],
  brands: [],
  priceSegments: [],
  productNumbers: [],
};


function getErrorMessage(
  error: unknown
): string {
  if (error instanceof Error) {
    return error.message;
  }

  return String(error);
}


function App() {
  const [
    backendStatus,
    setBackendStatus,
  ] = useState(
    "Checking backend..."
  );

  const [
    filterOptions,
    setFilterOptions,
  ] = useState<FilterOptions>(
    EMPTY_FILTER_OPTIONS
  );

  const [
    filters,
    setFilters,
  ] = useState<PricingFilters>(
    INITIAL_FILTERS
  );

  const [
    baselineRows,
    setBaselineRows,
  ] = useState<PricingRow[]>([]);

  const [
    scenarios,
    setScenarios,
  ] = useState<Scenario[]>([]);

  const [
    activeScenarioId,
    setActiveScenarioId,
  ] = useState("");

  const [
    loadingFilters,
    setLoadingFilters,
  ] = useState(true);

  const [
    loadingRows,
    setLoadingRows,
  ] = useState(false);

  const [
    recalculating,
    setRecalculating,
  ] = useState(false);

  const [
    errorMessage,
    setErrorMessage,
  ] = useState("");

  const [
    pnl,
    setPnl,
  ] = useState<PnlRow[]>([]);


  const activeScenario = useMemo(
    () =>
      scenarios.find(
        (scenario) =>
          scenario.id ===
          activeScenarioId
      ),
    [
      scenarios,
      activeScenarioId,
    ]
  );


  useEffect(() => {
    let isMounted = true;

    async function initializeApplication() {
      setLoadingFilters(true);

      try {
        const [
          healthResult,
          filterResult,
        ] = await Promise.all([
          getHealth(),
          getFilters(),
        ]);

        if (!isMounted) {
          return;
        }

        setBackendStatus(
          `${healthResult.application}: `
          + healthResult.status
        );

        setFilterOptions(
          filterResult
        );

        setFilters(
          (currentFilters) => ({
            ...currentFilters,

            periods:
              filterResult.periods.includes(
                "2027Q4"
              )
                ? ["2027Q4"]
                : [],

            cpuFamilies:
              filterResult.cpuFamilies.includes(
                "Alder Lake"
              )
                ? ["Alder Lake"]
                : [],
          })
        );

        setErrorMessage("");
      } catch (error) {
        if (!isMounted) {
          return;
        }

        setBackendStatus(
          "Backend connection failed"
        );

        setErrorMessage(
          getErrorMessage(error)
        );
      } finally {
        if (isMounted) {
          setLoadingFilters(false);
        }
      }
    }

    initializeApplication();

    return () => {
      isMounted = false;
    };
  }, []);


  function handleFilterChange(
    filterName: keyof PricingFilters,
    value: string
  ) {
    setFilters(
      (currentFilters) => ({
        ...currentFilters,
        [filterName]:
          value ? [value] : [],
      })
    );
  }


  function handleCellChange(
    rowIndex: number,
    field: EditablePricingField,
    value: number
  ) {
    setScenarios(
      (currentScenarios) =>
        currentScenarios.map(
          (scenario) => {
            if (
              scenario.id !==
              activeScenarioId
            ) {
              return scenario;
            }

            const updatedRows =
              scenario.rows.map(
                (row, index) => {
                  if (
                    index !== rowIndex
                  ) {
                    return row;
                  }

                  return {
                    ...row,
                    [field]: value
                  };
                }
              );

            return {
              ...scenario,
              rows: updatedRows,
            };
          }
        )
    );
  }


  async function handleLoadPricingData() {
    setLoadingRows(true);
    setErrorMessage("");

    try {
      const response =
        await queryPricing(filters);

      const copiedRows =
        structuredClone(
          response.rows
        );

      const scenarioId =
        crypto.randomUUID();

      const initialScenario: Scenario = {
        id: scenarioId,
        name: "Scenario A",

        rows:
          structuredClone(
            copiedRows
          ),

        actions: [],

        history: [
          {
            id:
              crypto.randomUUID(),

            timestamp:
              new Date()
                .toISOString(),

            source: "system",

            description:
              `Scenario created from `
              + `${response.rowCount} `
              + `filtered pricing rows.`,

            affectedRows:
              response.rowCount,
          },
        ],
      };

      setBaselineRows(
        structuredClone(
          copiedRows
        )
      );

      setScenarios([
        initialScenario,
      ]);

      setActiveScenarioId(
        scenarioId
      );

      setPnl([]);
      setErrorMessage("");
    } catch (error) {
      setErrorMessage(
        getErrorMessage(error)
      );
    } finally {
      setLoadingRows(false);
    }
  }


  async function handleRecalculate() {
    if (!activeScenario) {
      return;
    }

    setRecalculating(true);
    setErrorMessage("");

    try {
      const response =
        await calculateScenario({
          rows:
            activeScenario.rows,
          actions: [],
        });

      setScenarios(
        (currentScenarios) =>
          currentScenarios.map(
            (scenario) => {
              if (
                scenario.id !==
                activeScenarioId
              ) {
                return scenario;
              }

              return {
                ...scenario,

                rows:
                  structuredClone(
                    response.rows
                  ),

                history: [
                  ...scenario.history,

                  {
                    id:
                      crypto.randomUUID(),

                    timestamp:
                      new Date()
                        .toISOString(),

                    source: "grid",

                    description:
                      "Recalculated direct "
                      + "pricing-grid edits.",

                    affectedRows:
                      response.rows.length,
                  },
                ],
              };
            }
          )
      );

      setPnl(
        response.pnl
      );
    } catch (error) {
      setErrorMessage(
        getErrorMessage(error)
      );
    } finally {
      setRecalculating(false);
    }
  }


  return (
    <div
      className="app-shell"
      data-baseline-row-count={
        baselineRows.length
      }
    >
      <AppHeader
        scenarioName={
          activeScenario?.name
          ?? "No scenario loaded"
        }
        backendStatus={
          backendStatus
        }
        rowCount={
          activeScenario?.rows.length
          ?? 0
        }
      />

      <div className="workspace-layout">
        <FilterSidebar
          options={filterOptions}
          filters={filters}
          loadingFilters={
            loadingFilters
          }
          loadingRows={
            loadingRows
          }
          onFilterChange={
            handleFilterChange
          }
          onLoadData={
            handleLoadPricingData
          }
        />

        <main className="workspace-main">
          {errorMessage && (
            <div className="error-message">
              <strong>
                Application error
              </strong>

              <p>
                {errorMessage}
              </p>

              {backendStatus ===
                "Backend connection failed" && (
                <p>
                  Confirm Flask is running
                  at{" "}
                  <code>
                    http://127.0.0.1:5000
                  </code>
                  .
                </p>
              )}
            </div>
          )}

          {activeScenario ? (
            <div className="results-layout">
              <EditablePricingGrid
                rows={
                  activeScenario.rows
                }
                onCellChange={
                  handleCellChange
                }
                onRecalculate={
                  handleRecalculate
                }
                recalculating={
                  recalculating
                }
              />

              <PnLTable
                rows={pnl}
              />
            </div>
          ) : (
            <section className="welcome-card">
              <p className="section-label">
                Backend foundation complete
              </p>

              <h2>
                Load pricing data to begin
              </h2>

              <p>
                Select filters on the left,
                then load the matching
                pricing records.
              </p>
            </section>
          )}
        </main>
      </div>
    </div>
  );
}


export default App;