export interface ScenarioAction {
  id: string;
  field:
    | "Scenario Volume"
    | "Scenario ASP"
    | "Scenario Unit Cost";

  change_type:
    | "Percentage"
    | "Add Value"
    | "Set Value";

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