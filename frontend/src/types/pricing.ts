export interface PricingRow {
  "Profit Center Name": string;
  "Marketing Code Name": string;
  "Functional Core Group Code": string;
  "SnOP Supply Product Code": string;
  "Brand Level Grouping": string;
  "Price Segment Name": string;
  "Product Number": string;
  Period: string;

  "Baseline Revenue": number;
  "Baseline Volume": number;
  "Baseline ASP": number;
  "Baseline Unit Cost": number;

  "Scenario Volume": number;
  "Scenario ASP": number;
  "Scenario Unit Cost": number;

  "Baseline COGS"?: number;
  "Scenario Revenue"?: number;
  "Scenario COGS"?: number;
  "Baseline Product Margin"?: number;
  "Scenario Product Margin"?: number;
  "Baseline Margin %"?: number;
  "Scenario Margin %"?: number;
}

export interface PnlRow {
  metric: string;
  baseline: number;
  scenario: number;
  variance: number;
  variancePercent: number;
}

export interface FilterOptions {
  periods: string[];
  profitCenters: string[];
  cpuFamilies: string[];
  coreGroups: string[];
  snopProducts: string[];
  brands: string[];
  priceSegments: string[];
  productNumbers: string[];
}

export interface PricingFilters {
  periods: string[];
  profitCenters: string[];
  cpuFamilies: string[];
  coreGroups: string[];
  snopProducts: string[];
  brands: string[];
  priceSegments: string[];
  productNumbers: string[];
}