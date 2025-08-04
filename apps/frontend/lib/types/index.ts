export interface User {
  id: number;
  name: string;
  email: string;
}

export interface Dataset {
  id: string;
  shape: [number, number];
  columns: string[];
  memory_usage: number;
}

export interface DatasetMetadata {
  id: string;
  name: string;
  row_count: number;
  columns: ColumnInfo[];
}

export interface ColumnInfo {
  name: string;
  dtype: string;
  missing_count: number;
  unique_values: number;
  nullable: boolean;
  sample_values?: any[];
}

export interface DatasetPreview {
  head: Record<string, any>[];
  shape: [number, number];
  columns: string[];
  dtypes: Record<string, string>;
}

export interface StatisticsRequest {
  columns?: string[];
}

export interface CorrelationRequest {
  method?: 'pearson' | 'spearman' | 'kendall';
  threshold?: number;
}

export interface RegressionRequest {
  target: string;
  features: string[];
}

export interface ClusteringRequest {
  features: string[];
  n_clusters?: number;
}

export interface PCARequest {
  features: string[];
  n_components?: number;
}

export interface VisualizationRequest {
  type: 'histogram' | 'scatter' | 'line' | 'bar' | 'box' | 'heatmap' | 'pie' | '3d_scatter' | 'violin';
  config: Record<string, any>;
}

export interface ProcessDataRequest {
  operations: DataOperation[];
}

export interface DataOperation {
  type: 'clean' | 'filter' | 'aggregate';
  options?: Record<string, any>;
  filters?: FilterCondition[];
  group_by?: string[];
  aggregations?: Record<string, string[]>;
}

export interface FilterCondition {
  column: string;
  operator: 'eq' | 'ne' | 'gt' | 'lt' | 'gte' | 'lte' | 'in' | 'not_in';
  value: any;
}

export interface CacheStats {
  size: number;
  ttl: number;
  created_at?: string;
  last_accessed?: string;
}

export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}