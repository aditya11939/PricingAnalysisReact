export const pricingApi = {
  health: { method: 'GET', path: '/health' },
  filters: { method: 'GET', path: '/filters' },
  query: { method: 'POST', path: '/pricing/query' },
  calculateScenario: { method: 'POST', path: '/scenarios/calculate' },
  previewScenarioAction: { method: 'POST', path: '/scenarios/actions/preview' },
  volumeTransfer: { method: 'POST', path: '/scenarios/volume-transfer' },
} as const;
