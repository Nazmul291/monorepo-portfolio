export const formatters = {
  // Format large numbers with appropriate units
  formatNumber: (value: number, decimals: number = 2): string => {
    if (value === null || value === undefined || isNaN(value)) return 'N/A';
    
    const absValue = Math.abs(value);
    
    if (absValue >= 1e9) {
      return `${(value / 1e9).toFixed(decimals)}B`;
    } else if (absValue >= 1e6) {
      return `${(value / 1e6).toFixed(decimals)}M`;
    } else if (absValue >= 1e3) {
      return `${(value / 1e3).toFixed(decimals)}K`;
    } else if (absValue < 1 && absValue > 0) {
      return value.toFixed(4);
    } else {
      return value.toFixed(decimals);
    }
  },

  // Format as currency
  formatCurrency: (value: number, currency: string = 'USD'): string => {
    if (value === null || value === undefined || isNaN(value)) return 'N/A';
    
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  },

  // Format with thousand separators
  formatWithCommas: (value: number, decimals: number = 2): string => {
    if (value === null || value === undefined || isNaN(value)) return 'N/A';
    
    return new Intl.NumberFormat('en-US', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    }).format(value);
  },

  // Format as percentage
  formatPercentage: (value: number, decimals: number = 2): string => {
    if (value === null || value === undefined || isNaN(value)) return 'N/A';
    
    return `${(value * 100).toFixed(decimals)}%`;
  },

  // Smart format based on value characteristics
  smartFormat: (value: any, columnName?: string): string => {
    if (value === null || value === undefined) return 'null';
    if (typeof value === 'boolean') return value ? 'Yes' : 'No';
    if (typeof value === 'string') return value;
    
    const num = Number(value);
    if (isNaN(num)) return String(value);
    
    // Check if column name suggests currency
    if (columnName) {
      const lowerName = columnName.toLowerCase();
      if (lowerName.includes('price') || 
          lowerName.includes('cost') || 
          lowerName.includes('revenue') || 
          lowerName.includes('sales') ||
          lowerName.includes('amount') ||
          lowerName.includes('total')) {
        return formatters.formatCurrency(num);
      }
      
      if (lowerName.includes('percent') || lowerName.includes('rate')) {
        return formatters.formatPercentage(num / 100);
      }
      
      if (lowerName.includes('count') || lowerName.includes('quantity')) {
        return formatters.formatWithCommas(num, 0);
      }
    }
    
    // For large numbers, use thousand separators
    if (Math.abs(num) >= 1000) {
      return formatters.formatWithCommas(num);
    }
    
    // For small decimals
    if (Math.abs(num) < 1 && num !== 0) {
      return num.toFixed(4);
    }
    
    // Default formatting
    return formatters.formatWithCommas(num);
  },

  // Detect data type and format
  detectAndFormat: (value: any): { formatted: string; type: string } => {
    if (value === null || value === undefined) {
      return { formatted: 'null', type: 'null' };
    }
    
    if (typeof value === 'boolean') {
      return { formatted: value ? 'Yes' : 'No', type: 'boolean' };
    }
    
    if (typeof value === 'string') {
      // Check if it's a date
      const date = new Date(value);
      if (!isNaN(date.getTime()) && value.includes('-')) {
        return { 
          formatted: date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
          }), 
          type: 'date' 
        };
      }
      return { formatted: value, type: 'string' };
    }
    
    const num = Number(value);
    if (!isNaN(num)) {
      // Check if it looks like currency (has exactly 2 decimal places)
      const str = String(value);
      if (str.includes('.') && str.split('.')[1]?.length === 2) {
        return { 
          formatted: formatters.formatCurrency(num), 
          type: 'currency' 
        };
      }
      
      // Large numbers
      if (Math.abs(num) >= 10000) {
        return { 
          formatted: formatters.formatWithCommas(num), 
          type: 'large_number' 
        };
      }
      
      // Small decimals
      if (Math.abs(num) < 1 && num !== 0) {
        return { 
          formatted: num.toFixed(4), 
          type: 'decimal' 
        };
      }
      
      return { 
        formatted: formatters.formatWithCommas(num), 
        type: 'number' 
      };
    }
    
    return { formatted: String(value), type: 'unknown' };
  }
};

// Analyze a column of data to determine its type
export const analyzeColumn = (data: any[], columnName: string) => {
  const sample = data.slice(0, Math.min(100, data.length));
  const values = sample.map(row => row[columnName]).filter(v => v !== null && v !== undefined);
  
  if (values.length === 0) return { type: 'empty', stats: {} };
  
  // Check if all values are numbers
  const numbers = values.map(v => Number(v)).filter(n => !isNaN(n));
  
  if (numbers.length === values.length) {
    const min = Math.min(...numbers);
    const max = Math.max(...numbers);
    const avg = numbers.reduce((a, b) => a + b, 0) / numbers.length;
    const hasDecimals = numbers.some(n => n % 1 !== 0);
    
    let suggestedType = 'number';
    
    // Currency detection
    if (columnName.toLowerCase().match(/price|cost|revenue|sales|amount|total/)) {
      suggestedType = 'currency';
    }
    // Percentage detection
    else if (columnName.toLowerCase().match(/percent|rate/) || (min >= 0 && max <= 1)) {
      suggestedType = 'percentage';
    }
    // Count detection
    else if (!hasDecimals && min >= 0) {
      suggestedType = 'count';
    }
    
    return {
      type: suggestedType,
      stats: {
        min,
        max,
        avg,
        decimals: hasDecimals,
        range: max - min
      }
    };
  }
  
  // Check for dates
  const dates = values.filter(v => {
    const d = new Date(v);
    return !isNaN(d.getTime());
  });
  
  if (dates.length > values.length * 0.8) {
    return { type: 'date', stats: {} };
  }
  
  // Otherwise it's text
  return { type: 'text', stats: { uniqueValues: new Set(values).size } };
};