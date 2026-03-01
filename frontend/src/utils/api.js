import axios from 'axios';
import Papa from 'papaparse';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080';
const LOCAL_DEV_CSV_URL = '/local-data/extracted_drillholes.csv';
const LOCAL_DEV_MAX_ROWS = Number(import.meta.env.VITE_LOCAL_DATA_MAX_ROWS || 25000);

const api = axios.create({
  baseURL: API_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

const generateMockDrillHoles = (count = 100) => {
  const commodities = ['Lithium', 'Rare Earth Elements', 'Gold', 'Copper', 'Nickel'];
  const operators = ['Mineral Resources Ltd', 'Pilbara Minerals', 'IGO Limited', 'Northern Star'];
  
  return Array.from({ length: count }, (_, i) => ({
    id: `DH-${1000 + i}`,
    latitude: -30 + (Math.random() * 8), // WA region
    longitude: 115 + (Math.random() * 10),
    depth: Math.random() * 500 + 50,
    grade_li: Math.random() * 2,
    commodity: commodities[Math.floor(Math.random() * commodities.length)],
    operator: operators[Math.floor(Math.random() * operators.length)],
    date: new Date(2020 + Math.random() * 4, Math.floor(Math.random() * 12), 1).toISOString(),
    status: Math.random() > 0.5 ? 'Active' : 'Completed',
  }));
};

const generateMockProspectivity = (count = 50) => {
  return Array.from({ length: count }, (_, i) => ({
    id: `GRID-${i}`,
    latitude: -30 + (Math.random() * 8),
    longitude: 115 + (Math.random() * 10),
    score: Math.random(),
    confidence: 0.6 + (Math.random() * 0.4),
  }));
};

const normalizeCommodity = (value) => {
  if (!value) return 'Unknown';
  const trimmed = String(value).trim();
  if (trimmed.toUpperCase() === 'REE') return 'Rare Earth Elements';
  return trimmed
    .toLowerCase()
    .split(' ')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
};

const parseNumber = (value, fallback = 0) => {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
};

const mapCsvRowToDrillHole = (row, index) => {
  const latitude = parseNumber(row.LATITUDE ?? row.latitude, NaN);
  const longitude = parseNumber(row.LONGITUDE ?? row.longitude, NaN);

  if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
    return null;
  }

  return {
    id: row.HOLEID || row.COLLARID || `DH-${index + 1}`,
    latitude,
    longitude,
    depth: parseNumber(row.MAXDEPTH, 0),
    grade_li: parseNumber(row.grade_li, 0),
    commodity: normalizeCommodity(row.TARGET_COMMODITY || row.commodity),
    operator: row.OPERATOR || row.operator || 'Unknown',
    date: row.EXTRACT_DATE || row.PERIOD_TO || row.PERIOD_FROM || new Date().toISOString(),
    status: 'Completed',
  };
};

const applyDrillHoleFilters = (data, filters) => {
  if (!Array.isArray(data) || !filters) return data;

  const selectedCommodities = Array.isArray(filters.commodities) ? filters.commodities : [];
  const minGrade = Number(filters.minGrade ?? 0);
  const maxGrade = Number(filters.maxGrade ?? 100);

  return data.filter((item) => {
    const inCommodity =
      selectedCommodities.length === 0 || selectedCommodities.includes(item.commodity);
    const inGrade = item.grade_li >= minGrade && item.grade_li <= maxGrade;
    return inCommodity && inGrade;
  });
};

const loadLocalDevelopmentDrillHoles = async (filters = {}) => {
  return new Promise((resolve, reject) => {
    const parsedRows = [];
    const localCsvUrl =
      typeof window !== 'undefined'
        ? new URL(LOCAL_DEV_CSV_URL, window.location.origin).toString()
        : LOCAL_DEV_CSV_URL;

    Papa.parse(localCsvUrl, {
      download: true,
      header: true,
      skipEmptyLines: true,
      worker: false,
      step: (result, parser) => {
        const mapped = mapCsvRowToDrillHole(result.data, parsedRows.length);
        if (mapped) {
          parsedRows.push(mapped);
        }

        if (parsedRows.length >= LOCAL_DEV_MAX_ROWS) {
          parser.abort();
        }
      },
      complete: () => {
        if (parsedRows.length === 0) {
          reject(new Error('Local CSV exists but has no valid drill-hole rows.'));
          return;
        }

        resolve(applyDrillHoleFilters(parsedRows, filters));
      },
      error: (error) => {
        reject(error);
      },
    });
  });
};

/**
 * Fetch drill holes with optional filters
 */
export const fetchDrillHoles = async (filters = {}) => {
  if (import.meta.env.DEV) {
    try {
      return await loadLocalDevelopmentDrillHoles(filters);
    } catch (localError) {
      try {
        const response = await api.get('/api/drill-holes', { params: filters });
        return response.data;
      } catch (backendError) {
        throw new Error(
          'Drill-hole data not available. Add ../data/raw/ga_drill_holes/extracted_drillholes.csv and start with `make frontend` so it is copied to frontend/public/local-data/.'
        );
      }
    }
  }

  try {
    const response = await api.get('/api/drill-holes', { params: filters });
    return response.data;
  } catch (error) {
    throw new Error('Drill-hole API request failed and no fallback is configured.');
  }
};

/**
 * Fetch prospectivity heatmap data
 */
export const fetchProspectivity = async () => {
  try {
    const response = await api.get('/api/prospectivity');
    return response.data;
  } catch (error) {
    console.warn('Backend not available, using mock data:', error.message);
    return generateMockProspectivity(100);
  }
};

/**
 * Fetch drill target rankings
 */
export const fetchDrillTargets = async () => {
  try {
    const response = await api.get('/api/drill-targets');
    return response.data;
  } catch (error) {
    console.warn('Backend not available, using mock data');
    return [];
  }
};

/**
 * Fetch model information
 */
export const fetchModelInfo = async () => {
  try {
    const response = await api.get('/api/model-info');
    return response.data;
  } catch (error) {
    return {
      version: '1.0.0-dev',
      features: ['distance_to_fault', 'magnetic_score', 'lithology'],
      accuracy: 0.0,
      lastTrained: null,
    };
  }
};

/**
 * Fetch statistics
 */
export const fetchStatistics = async () => {
  try {
    const response = await api.get('/api/statistics');
    return response.data;
  } catch (error) {
    return {
      totalDrillHoles: 0,
      avgGrade: 0,
      topCommodities: [],
    };
  }
};

export default api;
