import { apiClient } from '../api';
import type {
  Dataset,
  DatasetMetadata,
  DatasetPreview,
  StatisticsRequest,
  CorrelationRequest,
  RegressionRequest,
  ClusteringRequest,
  PCARequest,
  VisualizationRequest,
  ProcessDataRequest,
  CacheStats,
} from '../types';

export class AnalyticsService {
  // Dataset Management
  async uploadDataset(file: File): Promise<{ dataset_id: string; metadata: DatasetMetadata }> {
    return apiClient.uploadFile('/api/analytics/upload', file);
  }

  async listDatasets(): Promise<{ datasets: Dataset[] }> {
    return apiClient.get('/api/analytics/datasets');
  }

  async previewDataset(datasetId: string, rows: number = 10): Promise<DatasetPreview> {
    return apiClient.get(`/api/analytics/datasets/${datasetId}/preview`, { rows });
  }

  async deleteDataset(datasetId: string): Promise<{ message: string }> {
    return apiClient.delete(`/api/analytics/datasets/${datasetId}`);
  }

  // Statistical Analysis
  async getStatistics(datasetId: string, request: StatisticsRequest): Promise<any> {
    return apiClient.post(`/api/analytics/datasets/${datasetId}/statistics`, request);
  }

  async getCorrelation(datasetId: string, request: CorrelationRequest): Promise<any> {
    return apiClient.post(`/api/analytics/datasets/${datasetId}/correlation`, request);
  }

  async performRegression(datasetId: string, request: RegressionRequest): Promise<any> {
    return apiClient.post(`/api/analytics/datasets/${datasetId}/regression`, request);
  }

  async performClustering(datasetId: string, request: ClusteringRequest): Promise<any> {
    return apiClient.post(`/api/analytics/datasets/${datasetId}/clustering`, request);
  }

  async performPCA(datasetId: string, request: PCARequest): Promise<any> {
    return apiClient.post(`/api/analytics/datasets/${datasetId}/pca`, request);
  }

  // Visualizations
  async createVisualization(datasetId: string, request: VisualizationRequest): Promise<any> {
    return apiClient.post(`/api/analytics/datasets/${datasetId}/visualize`, request);
  }

  // Data Processing
  async processData(datasetId: string, request: ProcessDataRequest): Promise<{
    new_dataset_id: string;
    shape: [number, number];
    operations_applied: number;
  }> {
    return apiClient.post(`/api/analytics/datasets/${datasetId}/process`, request);
  }

  // Export
  async exportDataset(datasetId: string, format: 'csv' | 'json' | 'excel'): Promise<Blob> {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000'}/api/analytics/datasets/${datasetId}/export?format=${format}`);
    if (!response.ok) {
      throw new Error(`Export failed: ${response.statusText}`);
    }
    return response.blob();
  }

  // Cache Management
  async getCacheStats(): Promise<CacheStats> {
    return apiClient.get('/api/analytics/cache/stats');
  }

  async clearCache(): Promise<{ message: string }> {
    return apiClient.post('/api/analytics/cache/clear');
  }
}

export const analyticsService = new AnalyticsService();