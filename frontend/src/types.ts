export type Tone = "neutral" | "positive" | "warning" | "negative";
export type ColumnKind = "date" | "number" | "category" | "text" | "boolean";

export interface ColumnProfile {
  key: string;
  label: string;
  kind: ColumnKind;
  missing_percent: number;
  unique_count: number;
}

export interface MappingDetail {
  field: string;
  source_column: string;
  method: string;
  confidence: number;
}

export interface DatasetInfo {
  id: string;
  name: string;
  sheet: string;
  sheets: string[];
  mode: "logistics" | "generic";
  total_rows: number;
  total_columns: number;
  date_column: string | null;
  date_min: string | null;
  date_max: string | null;
  columns: ColumnProfile[];
  mappings: MappingDetail[];
  warnings: string[];
}

export interface Metric {
  id: string;
  label: string;
  value: number | null;
  formatted: string;
  helper: string | null;
  tone: Tone;
}

export interface ChartSeries {
  key: string;
  label: string;
  color: string;
  format: "number" | "percent" | "currency" | "decimal";
}

export interface DashboardChart {
  id: string;
  title: string;
  description: string;
  type: "line" | "bar" | "horizontal_bar" | "donut" | "scatter" | "area";
  category_key: string;
  series: ChartSeries[];
  data: Record<string, unknown>[];
}

export interface Insight {
  title: string;
  description: string;
  tone: Tone;
}

export interface FilterOption {
  field: string;
  label: string;
  values: string[];
}

export interface DataTableResponse {
  columns: ColumnProfile[];
  rows: Record<string, unknown>[];
  total: number;
  page: number;
  page_size: number;
}

export interface DashboardResponse {
  dataset: DatasetInfo;
  visible_rows: number;
  filters: FilterOption[];
  metrics: Metric[];
  charts: DashboardChart[];
  insights: Insight[];
  table: DataTableResponse;
}

export interface FilterRequest {
  date_start: string | null;
  date_end: string | null;
  selections: Record<string, string[]>;
  search: string;
  page: number;
  page_size: number;
}
