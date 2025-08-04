'use client';

import { useState, useEffect } from 'react';
import { analyticsService } from '../../lib/services/analytics.service';
import type { Dataset, DatasetPreview } from '../../lib/types';
import { formatters } from '../../lib/utils/formatters';

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<string>('');
  const [preview, setPreview] = useState<DatasetPreview | null>(null);
  const [loading, setLoading] = useState(false);
  const [uploadLoading, setUploadLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [successMessage, setSuccessMessage] = useState<string>('');

  useEffect(() => {
    loadDatasets();
  }, []);

  const loadDatasets = async () => {
    try {
      setLoading(true);
      setError('');
      const response = await analyticsService.listDatasets();
      setDatasets(response.datasets);
    } catch (err) {
      setError('Failed to load datasets');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      setUploadLoading(true);
      setError('');
      setSuccessMessage('');
      const response = await analyticsService.uploadDataset(file);
      await loadDatasets();
      setSuccessMessage(`Dataset uploaded successfully! ID: ${response.dataset_id}`);
      setSelectedDataset(response.dataset_id);
      await loadPreview(response.dataset_id);
    } catch (err) {
      setError('Failed to upload file. Please ensure the file format is correct.');
    } finally {
      setUploadLoading(false);
    }
  };

  const loadPreview = async (datasetId: string) => {
    try {
      const response = await analyticsService.previewDataset(datasetId, 5);
      setPreview(response);
    } catch (err) {
      setError('Failed to load preview');
    }
  };

  const handleDatasetSelect = async (datasetId: string) => {
    setSelectedDataset(datasetId);
    setError('');
    setSuccessMessage('');
    await loadPreview(datasetId);
  };

  const handleDelete = async (datasetId: string) => {
    if (!confirm('Are you sure you want to delete this dataset?')) return;

    try {
      setError('');
      setSuccessMessage('');
      await analyticsService.deleteDataset(datasetId);
      await loadDatasets();
      setSuccessMessage('Dataset deleted successfully');
      if (selectedDataset === datasetId) {
        setSelectedDataset('');
        setPreview(null);
      }
    } catch (err) {
      setError('Failed to delete dataset');
    }
  };

  const handleExport = async (datasetId: string, format: 'csv' | 'json' | 'excel') => {
    try {
      setError('');
      const blob = await analyticsService.exportDataset(datasetId, format);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `dataset_${datasetId.slice(0, 8)}.${format === 'excel' ? 'xlsx' : format}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
      setSuccessMessage(`Dataset exported as ${format.toUpperCase()}`);
    } catch (err) {
      setError('Failed to export dataset');
    }
  };

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="min-h-screen">
      <div className="px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Dataset Manager</h1>
          <p className="mt-2 text-gray-600">Upload, manage, and export your datasets</p>
        </div>

        {error && (
          <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        {successMessage && (
          <div className="mb-4 bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg">
            {successMessage}
          </div>
        )}

        <div className="bg-white shadow rounded-lg p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Upload New Dataset</h2>
          <div className="flex items-center space-x-4">
            <label className="flex-1">
              <span className="sr-only">Choose file</span>
              <input
                type="file"
                accept=".csv,.json,.xlsx,.xls,.parquet"
                onChange={handleFileUpload}
                disabled={uploadLoading}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 disabled:opacity-50 disabled:cursor-not-allowed"
              />
            </label>
            {uploadLoading && (
              <div className="flex items-center">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600"></div>
                <span className="ml-2 text-sm text-gray-600">Uploading...</span>
              </div>
            )}
          </div>
          <p className="mt-2 text-xs text-gray-500">
            Supported formats: CSV, JSON, Excel (.xlsx, .xls), Parquet. Max size: 100MB
          </p>
        </div>

        <div className="bg-white shadow rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold">Available Datasets ({datasets.length})</h2>
          </div>

          {loading ? (
            <div className="p-6 text-center">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
              <p className="mt-2 text-gray-500">Loading datasets...</p>
            </div>
          ) : datasets.length === 0 ? (
            <div className="p-12 text-center">
              <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <h3 className="mt-2 text-sm font-medium text-gray-900">No datasets</h3>
              <p className="mt-1 text-sm text-gray-500">Get started by uploading a dataset.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Dataset ID
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Dimensions
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Columns
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Memory Usage
                    </th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {datasets.map((dataset) => (
                    <tr
                      key={dataset.id}
                      className={`hover:bg-gray-50 cursor-pointer ${
                        selectedDataset === dataset.id ? 'bg-blue-50' : ''
                      }`}
                      onClick={() => handleDatasetSelect(dataset.id)}
                    >
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {dataset.id.slice(0, 8)}...
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {dataset.shape[0]} x {dataset.shape[1]}
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-500">
                        <div className="max-w-xs truncate" title={dataset.columns.join(', ')}>
                          {dataset.columns.slice(0, 3).join(', ')}
                          {dataset.columns.length > 3 && ` ... +${dataset.columns.length - 3} more`}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {formatBytes(dataset.memory_usage)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleExport(dataset.id, 'csv');
                          }}
                          className="text-blue-600 hover:text-blue-900 mr-3"
                        >
                          CSV
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleExport(dataset.id, 'json');
                          }}
                          className="text-green-600 hover:text-green-900 mr-3"
                        >
                          JSON
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleExport(dataset.id, 'excel');
                          }}
                          className="text-purple-600 hover:text-purple-900 mr-3"
                        >
                          Excel
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDelete(dataset.id);
                          }}
                          className="text-red-600 hover:text-red-900"
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {selectedDataset && preview && (
          <div className="mt-6 bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Dataset Preview</h3>
            <div className="mb-4 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <span className="text-gray-500">Shape:</span>{' '}
                <span className="font-medium">{preview.shape[0]} rows x {preview.shape[1]} columns</span>
              </div>
              <div>
                <span className="text-gray-500">Dataset ID:</span>{' '}
                <span className="font-medium">{selectedDataset.slice(0, 8)}...</span>
              </div>
              <div>
                <span className="text-gray-500">Columns:</span>{' '}
                <span className="font-medium">{preview.columns.length}</span>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    {preview.columns.map((col) => (
                      <th
                        key={col}
                        className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                      >
                        {col}
                        <span className="block text-xs font-normal text-gray-400">
                          {preview.dtypes[col]}
                        </span>
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {preview.head.map((row, idx) => (
                    <tr key={idx}>
                      {preview.columns.map((col) => (
                        <td key={col} className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {formatters.smartFormat(row[col], col)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-2 text-xs text-gray-500 text-right">
              Showing first {preview.head.length} rows
            </p>
          </div>
        )}
      </div>
    </div>
  );
}