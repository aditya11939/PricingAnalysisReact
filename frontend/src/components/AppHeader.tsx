interface AppHeaderProps {
  scenarioName: string;
  backendStatus: string;
  rowCount: number;
}

function AppHeader({
  scenarioName,
  backendStatus,
  rowCount,
}: AppHeaderProps) {
  const backendConnected =
    backendStatus ===
    "Pricing Analysis Tool: healthy";

  const displayedScenarioName =
    scenarioName.trim() ||
    "No scenario loaded";

  return (
    <header className="app-header">
      <div className="app-header__brand">
        <p className="app-header__eyebrow">
          Pricing Analysis
        </p>

        <h1 className="app-header__title">
          Pricing Analysis Workbench
        </h1>
      </div>

      <div className="app-header__details">
        <div className="header-stat">
          <span className="header-stat__label">
            Current scenario
          </span>

          <strong className="header-stat__value">
            {displayedScenarioName}
          </strong>
        </div>

        <div className="header-stat">
          <span className="header-stat__label">
            Pricing rows
          </span>

          <strong className="header-stat__value">
            {rowCount.toLocaleString()}
          </strong>
        </div>

        <div
          className={
            backendConnected
              ? "connection-badge connection-badge--connected"
              : "connection-badge connection-badge--disconnected"
          }
        >
          <span
            className="connection-badge__dot"
            aria-hidden="true"
          />

          <span>{backendStatus}</span>
        </div>
      </div>
    </header>
  );
}

export default AppHeader;