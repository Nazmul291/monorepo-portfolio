import React from 'react';
import { analyzeColumn, formatters } from '../lib/utils/formatters';

interface DataAnalyzerProps {
  data: any[];
  columns: string[];
}

export const DataAnalyzer: React.FC<DataAnalyzerProps> = ({ data, columns }) => {
  if (!data || data.length === 0) return null;

  const analysis = columns.map(col => ({
    column: col,
    ...analyzeColumn(data, col)
  }));

  return (
    <div className="bg-white rounded-lg shadow p-6 mb-6">
      <h3 className="text-lg font-semibold mb-4">Data Analysis</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {analysis.map(({ column, type, stats }) => (
          <div key={column} className="border rounded-lg p-4 bg-gray-50">
            <h4 className="font-medium text-sm mb-2">{column}</h4>
            <div className="space-y-1 text-xs">
              <p>
                <span className="text-gray-500">Type:</span>{' '}
                <span className="font-medium">
                  {type === 'currency' && '=° Currency'}
                  {type === 'percentage' && '=Ê Percentage'}
                  {type === 'count' && '=" Count'}
                  {type === 'number' && '=" Number'}
                  {type === 'date' && '=Å Date'}
                  {type === 'text' && '=Ý Text'}
                  {type === 'empty' && '  Empty'}
                </span>
              </p>
              
              {stats.min !== undefined && (
                <>
                  <p>
                    <span className="text-gray-500">Range:</span>{' '}
                    {formatters.smartFormat(stats.min, column)} - {formatters.smartFormat(stats.max, column)}
                  </p>
                  <p>
                    <span className="text-gray-500">Average:</span>{' '}
                    {formatters.smartFormat(stats.avg, column)}
                  </p>
                </>
              )}
              
              {stats.uniqueValues !== undefined && (
                <p>
                  <span className="text-gray-500">Unique values:</span>{' '}
                  {stats.uniqueValues}
                </p>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6 p-4 bg-blue-50 rounded-lg">
        <h4 className="font-medium text-sm mb-2">Data Formatting Guide</h4>
        <div className="grid grid-cols-2 gap-2 text-xs">
          <div>
            <p className="font-medium">Your Numbers:</p>
            <ul className="space-y-1 mt-1">
              <li>60132.24 ’ {formatters.formatCurrency(60132.2435457181)}</li>
              <li>53666.09 ’ {formatters.formatCurrency(53666.09128310699)}</li>
              <li>24353.84 ’ {formatters.formatCurrency(24353.83752332814)}</li>
              <li>32383.10 ’ {formatters.formatCurrency(32383.100436013625)}</li>
            </ul>
          </div>
          <div>
            <p className="font-medium">Detected as:</p>
            <p className="mt-1">These appear to be monetary values (sales, revenue, or prices) based on their decimal precision and magnitude.</p>
            <p className="mt-2">The system automatically formats them as currency when column names contain keywords like "sales", "price", "revenue", "total", or "amount".</p>
          </div>
        </div>
      </div>
    </div>
  );
};