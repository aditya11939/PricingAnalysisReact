import {
  apiClient,
} from "./client";

import type {
  FilterOptions,
  PnlRow,
  PricingFilters,
  PricingRow,
} from "../types/pricing";
import type {
  ScenarioAction
} from "../types/scenario";

export interface HealthResponse {
  application: string;
  status: string;
}

export interface PricingQueryResponse {
  rows: PricingRow[];
  rowCount: number;
}

export async function getHealth():
Promise<HealthResponse> {
  const response =
    await apiClient.get<HealthResponse>(
      "/health"
    );

  return response.data;
}

export async function getFilters():
Promise<FilterOptions> {
  const response =
    await apiClient.get<FilterOptions>(
      "/filters"
    );

  return response.data;
}

export async function queryPricing(
  filters: PricingFilters
): Promise<PricingQueryResponse> {
  const response =
    await apiClient.post<PricingQueryResponse>(
      "/pricing/query",
      filters
    );

  return response.data;
}
export interface ScenarioCalculationRequest {
  rows: PricingRow[];
  actions: ScenarioAction[];
}

export interface ScenarioCalculationResponse {
  rows: PricingRow[];
  pnl: PnlRow[];
  affectedRows: number;
}
export async function calculateScenario(
  request: ScenarioCalculationRequest
): Promise<ScenarioCalculationResponse> {
  const response =
    await apiClient.post<ScenarioCalculationResponse>(
      "/scenarios/calculate",
      request
    );

  return response.data;
}