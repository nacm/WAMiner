// Helper function to format numbers
export const formatNumber = (num, decimals = 2) => {
  if (num === null || num === undefined) return 'N/A';
  return num.toFixed(decimals);
};

// Helper function to format large numbers with K, M suffixes
export const formatLargeNumber = (num) => {
  if (num === null || num === undefined) return 'N/A';
  if (num >= 1000000) return `${(num / 1000000).toFixed(1)}M`;
  if (num >= 1000) return `${(num / 1000).toFixed(1)}K`;
  return num.toString();
};

// Helper function to get color based on grade
export const getGradeColor = (grade) => {
  if (grade > 1.5) return '#dc2626'; // red-600
  if (grade > 1.0) return '#f59e0b'; // amber-500
  if (grade > 0.5) return '#eab308'; // yellow-500
  return '#3b82f6'; // blue-500
};

// Helper function to calculate statistics
export const calculateStats = (data, field) => {
  if (!data || data.length === 0) return { min: 0, max: 0, avg: 0, median: 0 };
  
  const values = data.map(d => d[field]).filter(v => v !== null && v !== undefined);
  if (values.length === 0) return { min: 0, max: 0, avg: 0, median: 0 };
  
  const sorted = [...values].sort((a, b) => a - b);
  const min = sorted[0];
  const max = sorted[sorted.length - 1];
  const sum = values.reduce((acc, val) => acc + val, 0);
  const avg = sum / values.length;
  const median = sorted[Math.floor(sorted.length / 2)];
  
  return { min, max, avg, median };
};

// Helper to group data by field
export const groupBy = (data, field) => {
  return data.reduce((acc, item) => {
    const key = item[field];
    if (!acc[key]) acc[key] = [];
    acc[key].push(item);
    return acc;
  }, {});
};

// Helper to filter data by bounds (for map viewport)
export const filterByBounds = (data, bounds) => {
  if (!bounds) return data;
  
  const { north, south, east, west } = bounds;
  return data.filter(item => 
    item.latitude >= south &&
    item.latitude <= north &&
    item.longitude >= west &&
    item.longitude <= east
  );
};

// Date formatting helper
export const formatDate = (dateString) => {
  if (!dateString) return 'N/A';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-AU', { 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric' 
  });
};

// Export GeoJSON helper
export const exportToGeoJSON = (drillHoles) => {
  const geojson = {
    type: 'FeatureCollection',
    features: drillHoles.map(dh => ({
      type: 'Feature',
      geometry: {
        type: 'Point',
        coordinates: [dh.longitude, dh.latitude]
      },
      properties: {
        id: dh.id,
        commodity: dh.commodity,
        grade_li: dh.grade_li,
        depth: dh.depth,
        operator: dh.operator,
        status: dh.status,
        date: dh.date
      }
    }))
  };
  
  return JSON.stringify(geojson, null, 2);
};

// Download helper
export const downloadFile = (content, filename, type = 'application/json') => {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};
