'use client';

import { useState, useEffect } from 'react';
import { analyticsService } from '../../lib/services/analytics.service';
import type { Dataset } from '../../lib/types';

export default function CorrelationPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<string>('');
  const [correlation, setCorrelation] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');

  useEffect(() => {
    loadDatasets();
  }, []);

  const loadDatasets = async () => {
    try {
      const response = await analyticsService.listDatasets();
      setDatasets(response.datasets);
    } catch (err) {
      console.error('Failed to load datasets');
    }
  };

  const calculateCorrelation = async () => {
    if (!selectedDataset) return;
    
    try {
      setLoading(true);
      setError('');
      setCorrelation(null);
      const response = await analyticsService.getCorrelation(selectedDataset, {
        method: 'pearson' // or 'spearman'
      });
      setCorrelation(response);
    } catch (err: any) {
      console.error('Failed to calculate correlation:', err);
      setError(err.message || 'Failed to calculate correlation. Please ensure the Flask backend is running.');
    } finally {
      setLoading(false);
    }
  };

  // Function to get color based on correlation value
  const getCorrelationColor = (value: number) => {
    if (value === 1) return 'bg-purple-600 text-white';
    if (value >= 0.7) return 'bg-blue-500 text-white';
    if (value >= 0.3) return 'bg-blue-300 text-gray-800';
    if (value >= -0.3) return 'bg-gray-100 text-gray-800';
    if (value >= -0.7) return 'bg-orange-300 text-gray-800';
    return 'bg-red-500 text-white';
  };

  const renderCorrelationMatrix = () => {
    if (!correlation || !correlation.correlation_matrix) return null;

    const matrix = correlation.correlation_matrix;
    const columns = Object.keys(matrix);

    return (
      <div className="overflow-auto">
        <table className="min-w-full">
          <thead>
            <tr>
              <th className="sticky left-0 bg-white p-2 text-xs font-semibold text-gray-700 border-b border-r">
                Variables
              </th>
              {columns.map((col) => (
                <th key={col} className="p-2 text-xs font-semibold text-gray-700 border-b whitespace-nowrap">
                  <div className="transform -rotate-45 origin-center">
                    {col.length > 15 ? col.substring(0, 15) + '...' : col}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {columns.map((row) => (
              <tr key={row}>
                <td className="sticky left-0 bg-white p-2 text-xs font-semibold text-gray-700 border-r whitespace-nowrap">
                  {row.length > 20 ? row.substring(0, 20) + '...' : row}
                </td>
                {columns.map((col) => {
                  const value = matrix[row][col];
                  const displayValue = typeof value === 'number' ? value.toFixed(2) : '—';
                  const colorClass = typeof value === 'number' ? getCorrelationColor(value) : 'bg-gray-50';
                  
                  return (
                    <td
                      key={col}
                      className={`p-2 text-center text-xs font-medium border ${colorClass}`}
                      title={`${row} vs ${col}: ${value}`}
                    >
                      {displayValue}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>

        {/* Color Legend */}
        <div className="mt-6 p-4 bg-gray-50 rounded-lg">
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Correlation Strength</h4>
          <div className="flex flex-wrap gap-2">
            <div className="flex items-center">
              <div className="w-4 h-4 bg-purple-600 rounded mr-2"></div>
              <span className="text-xs">Perfect (1.0)</span>
            </div>
            <div className="flex items-center">
              <div className="w-4 h-4 bg-blue-500 rounded mr-2"></div>
              <span className="text-xs">Strong (0.7 to 1.0)</span>
            </div>
            <div className="flex items-center">
              <div className="w-4 h-4 bg-blue-300 rounded mr-2"></div>
              <span className="text-xs">Moderate (0.3 to 0.7)</span>
            </div>
            <div className="flex items-center">
              <div className="w-4 h-4 bg-gray-100 rounded mr-2"></div>
              <span className="text-xs">Weak (-0.3 to 0.3)</span>
            </div>
            <div className="flex items-center">
              <div className="w-4 h-4 bg-orange-300 rounded mr-2"></div>
              <span className="text-xs">Moderate Negative (-0.7 to -0.3)</span>
            </div>
            <div className="flex items-center">
              <div className="w-4 h-4 bg-red-500 rounded mr-2"></div>
              <span className="text-xs">Strong Negative (-1.0 to -0.7)</span>
            </div>
          </div>
        </div>

        {/* Top Correlations */}
        {correlation.top_correlations && (
          <div className="mt-6 p-4 bg-gradient-to-r from-purple-50 to-blue-50 rounded-lg">
            <h4 className="text-sm font-semibold text-gray-800 mb-3">📊 Strongest Correlations</h4>
            <div className="space-y-2">
              {correlation.top_correlations.slice(0, 10).map((item: any, index: number) => (
                <div key={index} className="flex justify-between items-center bg-white p-2 rounded">
                  <span className="text-sm text-gray-700">
                    {item.var1} ↔ {item.var2}
                  </span>
                  <span className={`px-2 py-1 rounded text-xs font-bold ${
                    item.correlation > 0 ? 'bg-blue-100 text-blue-700' : 'bg-red-100 text-red-700'
                  }`}>
                    {item.correlation.toFixed(3)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="min-h-screen p-6">
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-pink-600">
          Correlation Analysis
        </h1>
        <p className="mt-2 text-gray-600">Discover relationships between variables in your data</p>
      </div>

      {error && (
        <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        <div className="lg:col-span-1">
          <div className="bg-white shadow-xl rounded-xl p-6 border border-purple-100">
            <h2 className="text-lg font-bold text-gray-800 mb-4">Configuration</h2>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500 mb-4"
            >
              <option value="">Choose a dataset...</option>
              {datasets.map(dataset => (
                <option key={dataset.id} value={dataset.id}>
                  {dataset.id.slice(0, 8)}... ({dataset.shape[0]} rows)
                </option>
              ))}
            </select>
            <button
              onClick={calculateCorrelation}
              disabled={!selectedDataset || loading}
              className="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold py-2 px-4 rounded-lg hover:from-purple-700 hover:to-pink-700 disabled:bg-gray-400"
            >
              {loading ? 'Calculating...' : 'Calculate Correlation'}
            </button>
          </div>
        </div>

        <div className="lg:col-span-3">
          <div className="bg-white shadow-xl rounded-xl p-6 border border-pink-100">
            <h2 className="text-lg font-bold text-gray-800 mb-4">Correlation Matrix</h2>
            {correlation ? (
              renderCorrelationMatrix()
            ) : (
              <div className="text-center py-12">
                <svg className="mx-auto h-24 w-24 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
                <p className="mt-4 text-gray-500">
                  Select a dataset to view correlation matrix
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}