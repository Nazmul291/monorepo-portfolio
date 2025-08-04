'use client';

import { useState, useEffect } from 'react';
import { analyticsService } from '../../lib/services/analytics.service';
import type { Dataset } from '../../lib/types';

export default function StatisticsPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<string>('');
  const [statistics, setStatistics] = useState<any>(null);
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

  const calculateStatistics = async () => {
    if (!selectedDataset) return;
    
    try {
      setLoading(true);
      setError('');
      setStatistics(null);
      // Pass an empty object or specific columns if needed
      const response = await analyticsService.getStatistics(selectedDataset, {
        columns: [] // Will calculate stats for all columns
      });
      console.log('Statistics response:', response); // Debug log
      setStatistics(response);
    } catch (err: any) {
      console.error('Failed to calculate statistics:', err);
      setError(err.message || 'Failed to calculate statistics. Please ensure the Flask backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen p-6">
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600">
          Statistical Analysis
        </h1>
        <p className="mt-2 text-gray-600">Perform detailed statistical analysis on your datasets</p>
      </div>

      {error && (
        <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <div className="bg-white shadow-xl rounded-xl p-6 border border-blue-100">
            <h2 className="text-lg font-bold text-gray-800 mb-4">Select Dataset</h2>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 mb-4"
            >
              <option value="">Choose a dataset...</option>
              {datasets.map(dataset => (
                <option key={dataset.id} value={dataset.id}>
                  {dataset.id.slice(0, 8)}... ({dataset.shape[0]} rows)
                </option>
              ))}
            </select>
            <button
              onClick={calculateStatistics}
              disabled={!selectedDataset || loading}
              className="w-full bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold py-2 px-4 rounded-lg hover:from-blue-700 hover:to-purple-700 disabled:bg-gray-400"
            >
              {loading ? 'Calculating...' : 'Calculate Statistics'}
            </button>
          </div>
        </div>

        <div className="lg:col-span-2">
          <div className="bg-white shadow-xl rounded-xl p-6 border border-purple-100">
            <h2 className="text-lg font-bold text-gray-800 mb-4">Results</h2>
            {statistics ? (
              <div className="space-y-6">
                {/* Summary Stats */}
                <div className="bg-gradient-to-r from-purple-50 to-blue-50 p-4 rounded-lg">
                  <h3 className="text-lg font-semibold text-gray-800 mb-3">Statistical Summary</h3>
                  {(() => {
                    // The Flask API returns: { summary: {...}, correlation_matrix: {...}, skewness: {...}, kurtosis: {...} }
                    // We want to display the summary statistics
                    let statsData = statistics.summary || statistics;
                    
                    // If we still don't have the right structure, check other common patterns
                    if (!statsData || typeof statsData !== 'object') {
                      statsData = statistics;
                    }
                    
                    // Check if we have proper statistics (with mean, std, etc.)
                    const hasProperStats = Object.values(statsData).some((val: any) => 
                      typeof val === 'object' && ('mean' in val || 'std' in val || 'min' in val || 'count' in val)
                    );
                    
                    if (!hasProperStats) {
                      // This might be the correlation matrix only, show a message
                      return (
                        <div className="space-y-4">
                          <div className="p-4 bg-yellow-50 rounded-lg">
                            <p className="text-yellow-800 font-semibold mb-2">
                              ℹ️ Statistics data structure unexpected
                            </p>
                            <p className="text-sm text-yellow-700">
                              The API response doesn't contain the expected statistics format. 
                              Showing raw data below.
                            </p>
                          </div>
                          <pre className="text-xs bg-gray-900 text-green-400 p-4 rounded overflow-auto">
                            {JSON.stringify(statistics, null, 2)}
                          </pre>
                        </div>
                      );
                    }
                    
                    return Object.entries(statsData).map(([column, stats]: [string, any]) => {
                      // Skip if not an object with stats
                      if (typeof stats !== 'object' || !stats) return null;
                      
                      return (
                        <div key={column} className="mb-6 bg-white p-4 rounded-lg shadow-sm">
                        <h4 className="font-bold text-purple-700 mb-3 text-lg border-b pb-2">
                          📊 {column}
                        </h4>
                        
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                          {/* Mean, Median, Mode */}
                          {stats.mean !== undefined && (
                            <div className="bg-blue-50 p-3 rounded">
                              <span className="text-xs text-blue-600 uppercase font-semibold">Mean</span>
                              <p className="text-xl font-bold text-blue-900">
                                {typeof stats.mean === 'number' ? stats.mean.toFixed(2) : stats.mean}
                              </p>
                            </div>
                          )}
                          
                          {stats.median !== undefined && (
                            <div className="bg-green-50 p-3 rounded">
                              <span className="text-xs text-green-600 uppercase font-semibold">Median</span>
                              <p className="text-xl font-bold text-green-900">
                                {typeof stats.median === 'number' ? stats.median.toFixed(2) : stats.median}
                              </p>
                            </div>
                          )}
                          
                          {stats.std !== undefined && (
                            <div className="bg-purple-50 p-3 rounded">
                              <span className="text-xs text-purple-600 uppercase font-semibold">Std Dev</span>
                              <p className="text-xl font-bold text-purple-900">
                                {typeof stats.std === 'number' ? stats.std.toFixed(2) : stats.std}
                              </p>
                            </div>
                          )}
                          
                          {/* Min and Max */}
                          {stats.min !== undefined && (
                            <div className="bg-orange-50 p-3 rounded">
                              <span className="text-xs text-orange-600 uppercase font-semibold">Min</span>
                              <p className="text-xl font-bold text-orange-900">
                                {typeof stats.min === 'number' ? stats.min.toFixed(2) : stats.min}
                              </p>
                            </div>
                          )}
                          
                          {stats.max !== undefined && (
                            <div className="bg-red-50 p-3 rounded">
                              <span className="text-xs text-red-600 uppercase font-semibold">Max</span>
                              <p className="text-xl font-bold text-red-900">
                                {typeof stats.max === 'number' ? stats.max.toFixed(2) : stats.max}
                              </p>
                            </div>
                          )}
                          
                          {/* Count */}
                          {stats.count !== undefined && (
                            <div className="bg-indigo-50 p-3 rounded">
                              <span className="text-xs text-indigo-600 uppercase font-semibold">Count</span>
                              <p className="text-xl font-bold text-indigo-900">
                                {stats.count}
                              </p>
                            </div>
                          )}
                          
                          {/* Quartiles */}
                          {stats['25%'] !== undefined && (
                            <div className="bg-teal-50 p-3 rounded">
                              <span className="text-xs text-teal-600 uppercase font-semibold">Q1 (25%)</span>
                              <p className="text-xl font-bold text-teal-900">
                                {typeof stats['25%'] === 'number' ? stats['25%'].toFixed(2) : stats['25%']}
                              </p>
                            </div>
                          )}
                          
                          {stats['50%'] !== undefined && (
                            <div className="bg-cyan-50 p-3 rounded">
                              <span className="text-xs text-cyan-600 uppercase font-semibold">Q2 (50%)</span>
                              <p className="text-xl font-bold text-cyan-900">
                                {typeof stats['50%'] === 'number' ? stats['50%'].toFixed(2) : stats['50%']}
                              </p>
                            </div>
                          )}
                          
                          {stats['75%'] !== undefined && (
                            <div className="bg-pink-50 p-3 rounded">
                              <span className="text-xs text-pink-600 uppercase font-semibold">Q3 (75%)</span>
                              <p className="text-xl font-bold text-pink-900">
                                {typeof stats['75%'] === 'number' ? stats['75%'].toFixed(2) : stats['75%']}
                              </p>
                            </div>
                          )}
                        </div>
                        
                        {/* Additional stats in a table */}
                        <div className="mt-4 text-sm">
                          <details className="cursor-pointer">
                            <summary className="font-semibold text-gray-700 hover:text-purple-700">
                              View All Statistics →
                            </summary>
                            <div className="mt-2 bg-gray-50 p-3 rounded">
                              <div className="grid grid-cols-2 gap-2 text-xs">
                                {Object.entries(stats).map(([key, value]: [string, any]) => {
                                  // Handle nested objects properly
                                  let displayValue = value;
                                  if (typeof value === 'object' && value !== null) {
                                    // If it's a nested object, try to extract a meaningful value
                                    displayValue = JSON.stringify(value, null, 2);
                                  } else if (typeof value === 'number') {
                                    displayValue = value.toFixed(4);
                                  } else {
                                    displayValue = String(value);
                                  }
                                  
                                  return (
                                    <div key={key} className="flex justify-between py-1 border-b border-gray-200">
                                      <span className="text-gray-600 font-medium">{key}:</span>
                                      <span className="text-gray-900 font-mono text-xs">
                                        {displayValue}
                                      </span>
                                    </div>
                                  );
                                })}
                              </div>
                            </div>
                          </details>
                        </div>
                      </div>
                      );
                    });
                  })()}
                </div>
                
                {/* Show correlation matrix if present */}
                {statistics.correlation_matrix && (
                  <div className="mt-6 bg-white p-4 rounded-lg shadow">
                    <h3 className="text-lg font-semibold text-gray-800 mb-3">Correlation Matrix</h3>
                    <p className="text-sm text-gray-600 mb-3">
                      Shows how variables are related to each other (values range from -1 to 1)
                    </p>
                    <div className="overflow-auto">
                      <table className="min-w-full text-xs">
                        <thead>
                          <tr>
                            <th className="p-2 text-left font-semibold bg-gray-50"></th>
                            {Object.keys(statistics.correlation_matrix).map(col => (
                              <th key={col} className="p-2 text-center font-semibold bg-gray-50 border-l">
                                {col.length > 12 ? col.substring(0, 12) + '...' : col}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {Object.entries(statistics.correlation_matrix).map(([row, values]: [string, any]) => (
                            <tr key={row}>
                              <td className="p-2 font-semibold bg-gray-50 border-t">
                                {row.length > 15 ? row.substring(0, 15) + '...' : row}
                              </td>
                              {Object.entries(values).map(([col, value]: [string, any]) => {
                                const numValue = typeof value === 'number' ? value : 0;
                                const color = numValue === 1 ? 'bg-purple-500 text-white' :
                                             numValue >= 0.7 ? 'bg-blue-400 text-white' :
                                             numValue >= 0.3 ? 'bg-blue-200' :
                                             numValue >= -0.3 ? 'bg-gray-100' :
                                             numValue >= -0.7 ? 'bg-orange-200' :
                                             'bg-red-400 text-white';
                                return (
                                  <td key={col} className={`p-2 text-center border-l border-t ${color}`}>
                                    {typeof value === 'number' ? value.toFixed(2) : '—'}
                                  </td>
                                );
                              })}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
                
                {/* Debug view - can be removed later */}
                <div className="mt-4">
                  <details className="cursor-pointer">
                    <summary className="text-sm font-semibold text-gray-600 hover:text-purple-700">
                      🔍 View Raw Response (Debug)
                    </summary>
                    <pre className="mt-2 bg-gray-900 text-green-400 p-4 rounded-lg overflow-auto text-xs">
                      {JSON.stringify(statistics, null, 2)}
                    </pre>
                  </details>
                </div>
              </div>
            ) : (
              <p className="text-gray-500 text-center py-8">
                Select a dataset and click calculate to see statistical analysis
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}