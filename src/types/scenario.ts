import type {
  PricingRow,
} from "./pricing";

export type ScenarioField =
  | "Scenario Volume"
  | "Scenario ASP"
  | "Scenario Unit Cost";

export type ChangeType =
  | "Percentage"
  | "Add Value"
  | "Set Value";

export interface ScenarioAction {
  id: string;
  field: ScenarioField;
  change_type: ChangeType;
  value: number;

  filters: {
    Period?: string[];
    "Marketing Code Name"?: string[];
    "Product Number"?: string[];
  };

  source:
    | "manual"
    | "grid"
    | "agent";
}

export interface HistoryEntry {
  id: string;
  timestamp: string;
  source:
    | "manual"
    | "grid"
    | "transfer"
    | "agent"
    | "system";
  description: string;
  affectedRows: number;
}

export interface Scenario {
  id: string;
  name: string;
  rows: PricingRow[];
  actions: ScenarioAction[];
  history: HistoryEntry[];
}