'use client';

import { useState, useEffect } from 'react';
import { analyticsService } from '../../lib/services/analytics.service';
import type { Dataset, DatasetPreview } from '../../lib/types';
import { formatters } from '../../lib/utils/formatters';

export default function Dashboard() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<string>('');
  const [preview, setPreview] = useState<DatasetPreview | null>(null);
  const [loading, setLoading] = useState(false);
  const [uploadLoading, setUploadLoading] = useState(false);
  const [error, setError] = useState<string>('');

  useEffect(() => {
    loadDatasets();
  }, []);

  const loadDatasets = async () => {
    try {
      setLoading(true);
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
      const response = await analyticsService.uploadDataset(file);
      await loadDatasets();
      setSelectedDataset(response.dataset_id);
    } catch (err) {
      setError('Failed to upload file');
    } finally {
      setUploadLoading(false);
    }
  };

  const loadPreview = async (datasetId: string) => {
    try {
      setLoading(true);
      const response = await analyticsService.previewDataset(datasetId);
      setPreview(response);
    } catch (err) {
      setError('Failed to load preview');
    } finally {
      setLoading(false);
    }
  };

  const handleDatasetSelect = async (datasetId: string) => {
    setSelectedDataset(datasetId);
    await loadPreview(datasetId);
  };

  const handleDelete = async (datasetId: string) => {
    if (!confirm('Are you sure you want to delete this dataset?')) return;

    try {
      await analyticsService.deleteDataset(datasetId);
      await loadDatasets();
      if (selectedDataset === datasetId) {
        setSelectedDataset('');
        setPreview(null);
      }
    } catch (err) {
      setError('Failed to delete dataset');
    }
  };

  const handleExport = async (format: 'csv' | 'json' | 'excel') => {
    if (!selectedDataset) return;

    try {
      const blob = await analyticsService.exportDataset(selectedDataset, format);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `dataset_${selectedDataset}.${format === 'excel' ? 'xlsx' : format}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError('Failed to export dataset');
    }
  };

  return (
    <div className="min-h-screen p-6">
      <div className="">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Analytics Dashboard</h1>
        
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-semibold mb-4">Upload Dataset</h2>
              <label className="block w-full">
                <span className="sr-only">Choose file</span>
                <input
                  type="file"
                  accept=".csv,.json,.xlsx,.xls,.parquet"
                  onChange={handleFileUpload}
                  disabled={uploadLoading}
                  className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 disabled:opacity-50"
                />
              </label>
              {uploadLoading && <p className="text-sm text-gray-500 mt-2">Uploading...</p>}
            </div>

            <div className="bg-white rounded-lg shadow p-6 mt-6">
              <h2 className="text-xl font-semibold mb-4">Available Datasets</h2>
              {loading ? (
                <p>Loading...</p>
              ) : datasets.length === 0 ? (
                <p className="text-gray-500">No datasets available</p>
              ) : (
                <ul className="space-y-2">
                  {datasets.map((dataset) => (
                    <li
                      key={dataset.id}
                      className={`p-3 rounded cursor-pointer transition-colors ${
                        selectedDataset === dataset.id
                          ? 'bg-blue-50 border-blue-300 border'
                          : 'hover:bg-gray-50 border border-transparent'
                      }`}
                    >
                      <div onClick={() => handleDatasetSelect(dataset.id)}>
                        <p className="font-medium text-sm">{dataset.id.slice(0, 8)}...</p>
                        <p className="text-xs text-gray-500">
                          Shape: {dataset.shape[0]} x {dataset.shape[1]}
                        </p>
                        <p className="text-xs text-gray-500">
                          Memory: {(dataset.memory_usage / 1024).toFixed(2)} KB
                        </p>
                      </div>
                      <button
                        onClick={() => handleDelete(dataset.id)}
                        className="text-red-600 text-xs mt-2 hover:underline"
                      >
                        Delete
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>

          <div className="lg:col-span-2">
            {selectedDataset && preview && (
              <div className="bg-white rounded-lg shadow p-6">
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-semibold">Dataset Preview</h2>
                  <div className="space-x-2">
                    <button
                      onClick={() => handleExport('csv')}
                      className="px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700"
                    >
                      Export CSV
                    </button>
                    <button
                      onClick={() => handleExport('json')}
                      className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700"
                    >
                      Export JSON
                    </button>
                    <button
                      onClick={() => handleExport('excel')}
                      className="px-3 py-1 text-sm bg-purple-600 text-white rounded hover:bg-purple-700"
                    >
                      Export Excel
                    </button>
                  </div>
                </div>

                <div className="mb-4">
                  <p className="text-sm text-gray-600">
                    <strong>Shape:</strong> {preview.shape[0]} rows x {preview.shape[1]} columns
                  </p>
                  <p className="text-sm text-gray-600">
                    <strong>Columns:</strong> {preview.columns.join(', ')}
                  </p>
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
              </div>
            )}

            {!selectedDataset && (
              <div className="bg-white rounded-lg shadow p-12 text-center">
                <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                <h3 className="mt-2 text-sm font-medium text-gray-900">No dataset selected</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Upload a new dataset or select an existing one to get started.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}