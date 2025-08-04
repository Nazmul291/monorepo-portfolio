'use client';

import { useState, useEffect } from 'react';
import { analyticsService } from '../../lib/services/analytics.service';
import type { Dataset, VisualizationRequest } from '../../lib/types';
import { formatters } from '../../lib/utils/formatters';
import {
  BarChart, Bar, LineChart, Line, ScatterChart, Scatter,
  PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer, Area, AreaChart
} from 'recharts';

const COLORS = ['#6366F1', '#8B5CF6', '#EC4899', '#F43F5E', '#F97316', '#EAB308', '#10B981', '#06B6D4'];

export default function VisualizationsPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<string>('');
  const [selectedColumns, setSelectedColumns] = useState<string[]>([]);
  const [visualizationType, setVisualizationType] = useState<string>('bar');
  const [sortByValue, setSortByValue] = useState<boolean>(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>('');
  const [chartData, setChartData] = useState<any>(null);
  const [previewData, setPreviewData] = useState<any[]>([]);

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

  const handleDatasetSelect = async (datasetId: string) => {
    setSelectedDataset(datasetId);
    const dataset = datasets.find(d => d.id === datasetId);
    if (dataset) {
      setSelectedColumns([]);
      // Load preview data for visualization
      try {
        const preview = await analyticsService.previewDataset(datasetId, 100);
        setPreviewData(preview.head);
      } catch (err) {
        console.error('Failed to load preview', err);
      }
    }
  };

  const handleVisualize = async () => {
    if (!selectedDataset || selectedColumns.length === 0) {
      setError('Please select a dataset and columns');
      return;
    }

    try {
      setLoading(true);
      setError('');
      
      // For client-side rendering, we'll use the preview data
      // instead of calling the Flask visualization endpoint
      setChartData({
        type: visualizationType,
        columns: selectedColumns,
        data: previewData
      });
    } catch (err) {
      setError('Failed to create visualization');
    } finally {
      setLoading(false);
    }
  };

  // Custom tooltip formatter with colorful design
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-gradient-to-br from-white to-purple-50 p-3 border border-purple-200 rounded-lg shadow-xl">
          <p className="text-sm font-bold text-gray-800 mb-1">{label}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} className="text-sm font-medium" style={{ color: entry.color }}>
              {entry.name}: {formatters.smartFormat(entry.value, entry.name)}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  const renderChart = () => {
    if (!chartData || !chartData.data || chartData.data.length === 0) return null;

    let data = chartData.data;
    const columns = chartData.columns;
    
    // Sort data based on preferences
    if (columns.length > 0 && visualizationType !== 'pie') {
      if (sortByValue && visualizationType === 'bar' && columns.length >= 2) {
        // Sort by Y-axis value (first Y column) for bar charts
        const yColumn = columns[1];
        const sortedData = [...data].sort((a, b) => {
          const aVal = parseFloat(String(a[yColumn]).replace(/[$,]/g, ''));
          const bVal = parseFloat(String(b[yColumn]).replace(/[$,]/g, ''));
          if (!isNaN(aVal) && !isNaN(bVal)) {
            return bVal - aVal; // Sort descending by value
          }
          return 0;
        });
        data = sortedData;
      } else {
        // Sort by X-axis column
        const xColumn = columns[0];
        const sortedData = [...data].sort((a, b) => {
          const aVal = a[xColumn];
          const bVal = b[xColumn];
          
          // Try to parse as numbers first
          const aNum = parseFloat(String(aVal).replace(/[$,]/g, ''));
          const bNum = parseFloat(String(bVal).replace(/[$,]/g, ''));
          
          if (!isNaN(aNum) && !isNaN(bNum)) {
            return aNum - bNum; // Sort numbers ascending
          }
          
          // If not numbers, sort as strings
          return String(aVal).localeCompare(String(bVal));
        });
        data = sortedData;
      }
    }
    
    // Create axis labels component - with arrows and better labeling
    const AxisLabels = ({ xLabel, yLabel }: { xLabel: string; yLabel: string }) => (
      <div className="flex justify-between text-sm mb-4 px-3">
        <div className="flex items-center space-x-2">
          <span className="text-purple-600 font-bold text-lg">↑</span>
          <span className="text-purple-700 font-medium bg-purple-50 px-3 py-1 rounded-full">{yLabel}</span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="text-blue-700 font-medium bg-blue-50 px-3 py-1 rounded-full">{xLabel}</span>
          <span className="text-blue-600 font-bold text-lg">→</span>
        </div>
      </div>
    );

    switch (visualizationType) {
      case 'bar':
        const barYLabel = columns.length === 1 ? 'Count' : (columns.length === 2 ? columns[1] : `Multiple (${columns.slice(1).length} series)`);
        return (
          <div>
            <AxisLabels 
              xLabel={columns[0]} 
              yLabel={barYLabel}
            />
            <ResponsiveContainer width="100%" height={500}>
              <BarChart data={data} margin={{ top: 20, right: 40, left: 60, bottom: 60 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis 
                  dataKey={columns[0]} 
                  tick={{ fontSize: 11 }}
                  interval="preserveStartEnd"
                />
                <YAxis 
                  tick={{ fontSize: 11 }}
                  tickFormatter={(value) => formatters.formatNumber(value)}
                  width={50}
                />
                <Tooltip content={<CustomTooltip />} />
                <Legend wrapperStyle={{ paddingTop: '20px' }} />
                {columns.slice(1).map((col, index) => (
                  <Bar 
                    key={col} 
                    dataKey={col} 
                    fill={COLORS[index % COLORS.length]} 
                    radius={[8, 8, 0, 0]}
                  />
                ))}
                {columns.length === 1 && (
                  <Bar 
                    dataKey={columns[0]} 
                    fill={COLORS[0]} 
                    radius={[8, 8, 0, 0]}
                  />
                )}
              </BarChart>
            </ResponsiveContainer>
          </div>
        );

      case 'line':
        const lineYLabel = columns.length === 1 ? columns[0] : (columns.length === 2 ? columns[1] : `Multiple (${columns.slice(1).length} series)`);
        return (
          <div>
            <AxisLabels 
              xLabel={columns[0]} 
              yLabel={lineYLabel}
            />
            <ResponsiveContainer width="100%" height={500}>
              <LineChart data={data} margin={{ top: 20, right: 40, left: 60, bottom: 60 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis 
                  dataKey={columns[0]}
                  tick={{ fontSize: 11 }}
                  interval="preserveStartEnd"
                />
                <YAxis 
                  tick={{ fontSize: 11 }}
                  tickFormatter={(value) => formatters.formatNumber(value)}
                  width={50}
                />
                <Tooltip content={<CustomTooltip />} />
                <Legend wrapperStyle={{ paddingTop: '20px' }} />
                {columns.slice(1).map((col, index) => (
                  <Line 
                    key={col} 
                    type="monotone" 
                    dataKey={col} 
                    stroke={COLORS[index % COLORS.length]}
                    strokeWidth={3}
                    dot={{ r: 4, fill: COLORS[index % COLORS.length] }}
                    activeDot={{ r: 6 }}
                  />
                ))}
                {columns.length === 1 && (
                  <Line 
                    type="monotone" 
                    dataKey={columns[0]} 
                    stroke={COLORS[0]} 
                    strokeWidth={3}
                    dot={{ r: 4, fill: COLORS[0] }}
                    activeDot={{ r: 6 }}
                  />
                )}
              </LineChart>
            </ResponsiveContainer>
          </div>
        );

      case 'scatter':
        if (columns.length >= 2) {
          return (
            <div>
              <AxisLabels 
                xLabel={columns[0]} 
                yLabel={columns[1]}
            />
              <ResponsiveContainer width="100%" height={500}>
                <ScatterChart margin={{ top: 20, right: 40, left: 60, bottom: 60 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                  <XAxis 
                    dataKey={columns[0]} 
                    name={columns[0]}
                    tick={{ fontSize: 11 }}
                  />
                  <YAxis 
                    dataKey={columns[1]} 
                    name={columns[1]}
                    tick={{ fontSize: 11 }}
                    width={50}
                  />
                  <Tooltip 
                    cursor={{ strokeDasharray: '3 3' }}
                    content={<CustomTooltip />}
                  />
                  <Scatter 
                    name={`${columns[0]} vs ${columns[1]}`} 
                    data={data} 
                    fill={COLORS[0]}
                    shape="circle"
                  />
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          );
        }
        return (
          <div className="text-center py-8">
            <p className="text-gray-600">Please select at least 2 columns for scatter plot</p>
          </div>
        );

      case 'pie':
        const pieColumn = columns[0];
        // Aggregate data for pie chart
        const aggregated: Record<string, number> = {};
        data.forEach((row: any) => {
          const key = String(row[pieColumn]);
          aggregated[key] = (aggregated[key] || 0) + 1;
        });
        const pieData = Object.entries(aggregated)
          .map(([name, value]) => ({ name, value }))
          .sort((a, b) => b.value - a.value)
          .slice(0, 10); // Limit to top 10 for clarity

        return (
          <div>
            <div className="text-base font-semibold text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-pink-600 mb-4">
              Distribution of {pieColumn}
              {pieData.length < Object.keys(aggregated).length && (
                <span className="ml-2 text-sm text-gray-500">
                  (Top {pieData.length} of {Object.keys(aggregated).length})
                </span>
              )}
            </div>
            <ResponsiveContainer width="100%" height={500}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={140}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip 
                  content={({ active, payload }: any) => {
                    if (active && payload && payload.length) {
                      return (
                        <div className="bg-white p-3 border border-gray-200 rounded shadow-lg">
                          <p className="text-sm font-semibold">{pieColumn}</p>
                          <p className="text-sm">{payload[0].name}: {payload[0].value} occurrences</p>
                          <p className="text-sm">Percentage: {((payload[0].value / data.length) * 100).toFixed(1)}%</p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        );

      case 'area':
        return (
          <ResponsiveContainer width="100%" height={500}>
            <AreaChart data={data} margin={{ top: 20, right: 40, left: 60, bottom: 60 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey={columns[0]} 
                tick={{ fontSize: 11 }}
                interval="preserveStartEnd"
              />
              <YAxis 
                tick={{ fontSize: 11 }}
                tickFormatter={(value) => formatters.formatNumber(value)}
                width={45}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend wrapperStyle={{ paddingTop: '20px' }} />
              {columns.slice(1).map((col, index) => (
                <Area 
                  key={col}
                  type="monotone" 
                  dataKey={col} 
                  stackId="1"
                  stroke={COLORS[index % COLORS.length]}
                  fill={COLORS[index % COLORS.length]}
                  fillOpacity={0.8}
                />
              ))}
              {columns.length === 1 && (
                <Area 
                  type="monotone" 
                  dataKey={columns[0]} 
                  stroke={COLORS[0]} 
                  fill={COLORS[0]}
                  fillOpacity={0.8}
                />
              )}
            </AreaChart>
          </ResponsiveContainer>
        );

      case 'histogram':
        // Create histogram bins
        const histColumn = columns[0];
        const rawValues = data.map((d: any) => d[histColumn]);
        
        // Convert to numbers and filter out non-numeric values
        const numericValues = rawValues
          .map((v: any) => {
            if (typeof v === 'number') return v;
            if (typeof v === 'string') {
              const parsed = parseFloat(v.replace(/[$,]/g, ''));
              return isNaN(parsed) ? null : parsed;
            }
            return null;
          })
          .filter((v: any) => v !== null && !isNaN(v));

        if (numericValues.length === 0) {
          return (
            <div className="text-center py-8">
              <p className="text-gray-600">No numeric data available for histogram</p>
              <p className="text-sm text-gray-500 mt-2">
                Column "{histColumn}" contains non-numeric values
              </p>
            </div>
          );
        }

        const min = Math.min(...numericValues);
        const max = Math.max(...numericValues);
        const range = max - min;
        
        // Determine appropriate bin count based on data
        const binCount = Math.min(20, Math.ceil(Math.sqrt(numericValues.length)));
        const binSize = range / binCount;
        
        const bins: any[] = [];
        for (let i = 0; i < binCount; i++) {
          const binStart = min + i * binSize;
          const binEnd = binStart + binSize;
          const count = numericValues.filter((v: number) => {
            if (i === binCount - 1) {
              // Include max value in last bin
              return v >= binStart && v <= binEnd;
            }
            return v >= binStart && v < binEnd;
          }).length;
          
          bins.push({
            range: `${formatters.formatNumber(binStart, 1)}-${formatters.formatNumber(binEnd, 1)}`,
            rawStart: binStart,
            rawEnd: binEnd,
            count,
            percentage: ((count / numericValues.length) * 100).toFixed(1)
          });
        }

        return (
          <div>
            <div className="text-base font-semibold text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-blue-600 mb-4">
              Distribution of {histColumn}
            </div>
            <AxisLabels 
              xLabel={histColumn} 
              yLabel="Frequency"
            />
            <ResponsiveContainer width="100%" height={500}>
              <BarChart data={bins} margin={{ top: 20, right: 40, left: 60, bottom: 100 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis 
                  dataKey="range" 
                  angle={-45} 
                  textAnchor="end" 
                  height={100}
                  interval={Math.floor(binCount / 8)}
                  tick={{ fontSize: 10 }}
                />
                <YAxis 
                  tick={{ fontSize: 11 }}
                  tickFormatter={(value) => formatters.formatNumber(value)}
                  width={50}
                />
                <Tooltip 
                  content={({ active, payload }: any) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-gradient-to-br from-indigo-50 to-purple-50 p-3 border border-indigo-200 rounded-lg shadow-xl">
                          <p className="text-sm font-bold text-indigo-900">{data.range}</p>
                          <p className="text-sm text-indigo-700">Count: {data.count}</p>
                          <p className="text-sm font-medium text-purple-600">({data.percentage}%)</p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar dataKey="count" fill={COLORS[0]} radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        );

      default:
        return (
          <div className="text-center py-8">
            <p className="text-gray-600">Chart type not implemented: {visualizationType}</p>
            <pre className="mt-4 text-xs bg-gray-100 p-4 rounded overflow-auto max-h-96">
              {JSON.stringify(data.slice(0, 10), null, 2)}
            </pre>
          </div>
        );
    }
  };

  const selectedDatasetInfo = datasets.find(d => d.id === selectedDataset);

  return (
    <div className="min-h-screen">
      <div className="px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-600 via-pink-600 to-blue-600">
            Data Visualizations
          </h1>
          <p className="mt-2 text-gray-600">Create beautiful, interactive charts and graphs from your datasets</p>
        </div>

        {error && (
          <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1">
            <div className="bg-white shadow-xl rounded-xl p-6 border border-purple-100">
              <h2 className="text-lg font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-blue-600 mb-4">
                Configuration
              </h2>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Select Dataset
                  </label>
                  <select
                    value={selectedDataset}
                    onChange={(e) => handleDatasetSelect(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="">Choose a dataset...</option>
                    {datasets.map(dataset => (
                      <option key={dataset.id} value={dataset.id}>
                        {dataset.id.slice(0, 8)}... ({dataset.shape[0]} rows)
                      </option>
                    ))}
                  </select>
                </div>

                {selectedDatasetInfo && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Select Columns
                    </label>
                    <div className="max-h-48 overflow-y-auto border border-gray-200 rounded-md p-2">
                      {selectedDatasetInfo.columns.map(col => (
                        <label key={col} className="flex items-center py-1">
                          <input
                            type="checkbox"
                            checked={selectedColumns.includes(col)}
                            onChange={(e) => {
                              if (e.target.checked) {
                                setSelectedColumns([...selectedColumns, col]);
                              } else {
                                setSelectedColumns(selectedColumns.filter(c => c !== col));
                              }
                            }}
                            className="mr-2"
                          />
                          <span className="text-sm">{col}</span>
                        </label>
                      ))}
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      Selected: {selectedColumns.length} column(s)
                    </p>
                  </div>
                )}

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Visualization Type
                  </label>
                  <select
                    value={visualizationType}
                    onChange={(e) => setVisualizationType(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="bar">Bar Chart</option>
                    <option value="line">Line Chart</option>
                    <option value="scatter">Scatter Plot</option>
                    <option value="pie">Pie Chart</option>
                    <option value="area">Area Chart</option>
                    <option value="histogram">Histogram</option>
                  </select>
                </div>

                {visualizationType === 'bar' && selectedColumns.length >= 2 && (
                  <div className="flex items-center space-x-2">
                    <input
                      type="checkbox"
                      id="sortByValue"
                      checked={sortByValue}
                      onChange={(e) => setSortByValue(e.target.checked)}
                      className="rounded border-gray-300 text-purple-600 focus:ring-purple-500"
                    />
                    <label htmlFor="sortByValue" className="text-sm text-gray-700">
                      Sort bars by height (highest first)
                    </label>
                  </div>
                )}

                <button
                  onClick={handleVisualize}
                  disabled={loading || !selectedDataset || selectedColumns.length === 0}
                  className="w-full bg-gradient-to-r from-purple-600 to-blue-600 text-white font-semibold py-3 px-4 rounded-lg hover:from-purple-700 hover:to-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transform transition hover:scale-105 shadow-lg"
                >
                  {loading ? 'Creating...' : 'Create Visualization'}
                </button>
              </div>
            </div>

            <div className="bg-gradient-to-br from-purple-50 to-blue-50 shadow-lg rounded-xl p-6 mt-6 border border-purple-200">
              <h3 className="text-sm font-bold text-purple-700 mb-2">💡 Tips</h3>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Bar Chart: Select columns to compare values</li>
                <li>• Line Chart: Great for time series data</li>
                <li>• Scatter Plot: Select 2 columns for X and Y axes</li>
                <li>• Pie Chart: Shows distribution of a single column</li>
                <li>• Area Chart: Stacked area for multiple series</li>
                <li>• Histogram: Distribution of a numeric column</li>
              </ul>
            </div>
          </div>

          <div className="lg:col-span-2">
            <div className="bg-white shadow-xl rounded-xl p-6 border border-blue-100">
              <h2 className="text-lg font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600 mb-4">
                Visualization
              </h2>
              
              {chartData ? (
                <div>
                  <div className="mb-4">
                    <p className="text-sm text-gray-600">
                      <strong>Type:</strong> {visualizationType.charAt(0).toUpperCase() + visualizationType.slice(1)} Chart
                    </p>
                    <p className="text-sm text-gray-600">
                      <strong>Columns:</strong> {selectedColumns.join(', ')}
                    </p>
                    <p className="text-sm text-gray-600">
                      <strong>Data Points:</strong> {chartData.data.length}
                    </p>
                  </div>
                  <div className="bg-gradient-to-br from-gray-50 via-purple-50/30 to-blue-50/30 p-6 rounded-xl">
                    {renderChart()}
                  </div>
                </div>
              ) : (
                <div className="text-center py-12">
                  <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 3.055A9.001 9.001 0 1020.945 13H11V3.055z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20.488 9H15V3.512A9.025 9.025 0 0120.488 9z" />
                  </svg>
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No visualization</h3>
                  <p className="mt-1 text-sm text-gray-500">
                    Select a dataset and columns to create a visualization
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}