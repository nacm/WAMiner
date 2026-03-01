# 🗺️ Frontend Implementation Guide

## Overview

The MineExplorer frontend is a modern, interactive web application for visualizing mineral exploration data across Western Australia. Built entirely with open-source technologies, it provides an intuitive interface for geologists, exploration companies, and investors.

## Architecture

### Component Hierarchy

```
App
├── Header (Brand, title, actions)
├── Sidebar (Layer controls, filters, statistics)
└── MapView (Main map visualization)
    ├── TileLayer (Base map - OpenStreetMap)
    ├── TileLayer (Terrain overlay - Stamen)
    ├── CircleMarkers (Drill holes)
    ├── HeatmapLayer (Prospectivity scores)
    └── Legend (Map legend)
```

### Data Flow

```
User Interaction
      ↓
State Update (React useState)
      ↓
API Call (axios) → Backend or Mock Data
      ↓
Data Processing
      ↓
Component Re-render
      ↓
Map Update (Leaflet)
```

## Key Technologies

### 1. **Leaflet** (Mapping)

**Why Leaflet over Mapbox?**
- ✅ Fully open source (BSD 2-Clause)
- ✅ No API keys required
- ✅ Lightweight (39 KB gzipped)
- ✅ Extensive plugin ecosystem
- ✅ Works offline
- ❌ Mapbox requires API key and has usage limits

**Usage:**
```javascript
import { MapContainer, TileLayer, CircleMarker } from 'react-leaflet';

<MapContainer center={[-30, 120]} zoom={6}>
  <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
  <CircleMarker center={[-30, 120]} />
</MapContainer>
```

### 2. **React-Leaflet** (React Integration)

Provides React components for Leaflet:
- MapContainer, TileLayer, Marker, Popup
- CircleMarker for drill holes
- Hooks: useMap, useMapEvents

### 3. **Leaflet.heat** (Heatmap Layer)

For prospectivity heatmaps:
```javascript
L.heatLayer(data, {
  radius: 25,
  blur: 35,
  gradient: { 0.0: 'blue', 1.0: 'red' }
})
```

### 4. **Vite** (Build Tool)

- Fast HMR (Hot Module Replacement)
- Optimized production builds
- Modern ES modules
- Better than Create React App

### 5. **TailwindCSS** (Styling)

Utility-first CSS framework:
```jsx
<div className="bg-slate-900 rounded-lg p-4 shadow-xl">
```

## Component Details

### MapView.jsx

**Purpose:** Main map rendering and drill hole visualization

**Key Features:**
- Dynamic marker sizing based on grade
- Color-coded markers (red = high grade, blue = low grade)
- Interactive popups with drill hole details
- Auto-fit bounds to data
- Multiple base layers

**Marker Logic:**
```javascript
const getMarkerColor = (grade_li) => {
  if (grade_li > 1.5) return '#dc2626'; // High
  if (grade_li > 1.0) return '#f59e0b'; // Medium
  if (grade_li > 0.5) return '#eab308'; // Low-medium
  return '#3b82f6';                      // Low
};
```

### Sidebar.jsx

**Purpose:** Layer controls and data filtering

**Sections:**
1. **Data Layers** - Toggle visibility of different map layers
2. **Filters** - Filter by grade, commodity, date
3. **Statistics** - Real-time data statistics

**State Management:**
```javascript
// Layer visibility
const [layers, setLayers] = useState({
  drillHoles: true,
  prospectivity: false,
  faults: false
});

// Filters
const [filters, setFilters] = useState({
  minGrade: 0,
  maxGrade: 100,
  commodities: ['Lithium']
});
```

### HeatmapLayer.jsx

**Purpose:** Render prospectivity heatmap

**Implementation:**
- Uses Leaflet.heat plugin
- Converts prospectivity scores to heatmap intensity
- Custom gradient (blue → purple → orange → red)
- Updates reactively when data changes

### Legend.jsx

**Purpose:** Map legend showing layer symbology

**Dynamic Display:**
- Only shows legend for active layers
- Color scales for drill holes by grade
- Gradient for prospectivity
- Line/polygon styles for other layers

## API Integration

### Mock Data Fallback

The application includes built-in mock data generation:

```javascript
// In src/utils/api.js
export const fetchDrillHoles = async (filters) => {
  try {
    const response = await api.get('/api/drill-holes', { params: filters });
    return response.data;
  } catch (error) {
    // Fallback to mock data if backend unavailable
    return generateMockDrillHoles(150);
  }
};
```

**Mock Data Features:**
- 150 realistic drill holes in WA region
- Random but realistic grades, depths, commodities
- Various operators and statuses
- Enables frontend development without backend

### Real Backend Integration

Expected API response format:

```json
{
  "drillHoles": [
    {
      "id": "DH-1001",
      "latitude": -30.5,
      "longitude": 119.8,
      "depth": 250.5,
      "grade_li": 1.25,
      "commodity": "Lithium",
      "operator": "Pilbara Minerals",
      "date": "2023-05-15T00:00:00Z",
      "status": "Completed"
    }
  ]
}
```

## Styling System

### Dark Theme

All components use a dark color palette:
- Background: `#0f172a` (slate-950)
- Cards: `#1e293b` (slate-900)
- Borders: `#334155` (slate-700)
- Text: `#f8fafc` (slate-50)

### Color Palette

```javascript
// Mining-specific colors (tailwind.config.js)
colors: {
  mining: {
    primary: '#1e3a8a',   // Blue
    secondary: '#059669', // Green
    accent: '#f59e0b',    // Amber
    danger: '#dc2626',    // Red
  }
}
```

### Responsive Design

Uses Tailwind breakpoints:
```jsx
<div className="hidden md:block lg:flex">
  {/* Responsive layout */}
</div>
```

## Performance Optimizations

### 1. Memoization

```javascript
const drillHoleMarkers = useMemo(() => {
  return drillHoles.map(dh => (
    <CircleMarker key={dh.id} ... />
  ));
}, [drillHoles, layers.drillHoles]);
```

### 2. Lazy Loading

Components render only when needed:
```javascript
{layers.prospectivity && prospectivityData.length > 0 && (
  <HeatmapLayer data={prospectivityData} />
)}
```

### 3. Debounced Filtering

User filter inputs are debounced to prevent excessive re-renders.

## Deployment Options

### 1. Docker

```dockerfile
FROM node:18-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
```

### 2. Google Cloud Run

```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/frontend
gcloud run deploy frontend \
  --image gcr.io/PROJECT_ID/frontend \
  --platform managed
```

### 3. Static Hosting

Build and deploy to any static host:
```bash
npm run build
# Upload dist/ to Netlify, Vercel, GitHub Pages, etc.
```

## Future Enhancements

### Phase 2 Features (Weeks 4-6)
- [ ] Geological fault lines layer
- [ ] Mining tenement boundaries
- [ ] Distance-to-fault visualization
- [ ] Advanced filtering by operator
- [ ] Date range filtering

### Phase 3 Features (Weeks 7-9)
- [ ] Geophysical data overlays (magnetic, gravity)
- [ ] 3D terrain visualization
- [ ] Side-by-side map comparison
- [ ] Custom prospectivity model weights

### Phase 4 Features (Weeks 10-12)
- [ ] Satellite imagery integration
- [ ] NDVI and alteration indices
- [ ] Analytics dashboard with charts
- [ ] Drill target ranking table
- [ ] Export reports (PDF, Excel)
- [ ] User accounts and saved searches

## Testing

### Manual Testing Checklist

- [ ] Map loads with default center in WA
- [ ] Drill holes render with correct colors
- [ ] Layer toggles work correctly
- [ ] Filters update map display
- [ ] Popups show correct information
- [ ] Legend displays for active layers
- [ ] Heatmap renders when enabled
- [ ] Statistics update in sidebar
- [ ] Export functionality works
- [ ] Responsive on different screen sizes

### Browser Compatibility

Tested on:
- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+

### Performance Targets

- Initial load: < 2 seconds
- Map interaction: < 100ms response
- Render 1000 markers: < 500ms
- Filter update: < 200ms

## Troubleshooting

### Common Issues

**1. Markers not visible**
- Check Leaflet CSS is loaded in index.html
- Verify data has valid latitude/longitude

**2. Heatmap not rendering**
- Ensure leaflet.heat is installed
- Check prospectivity data format
- Verify layer is toggled on

**3. Build errors**
- Clear node_modules and reinstall
- Check Node.js version (18+)
- Verify all imports are correct

**4. CORS errors**
- Configure backend CORS headers
- Use Vite proxy in development
- Check API_URL in .env

## Code Quality

### ESLint Rules

```json
{
  "rules": {
    "react/prop-types": "off",
    "no-unused-vars": "warn"
  }
}
```

### Prettier Formatting

```json
{
  "semi": true,
  "singleQuote": true,
  "printWidth": 100
}
```

## Resources

- **Leaflet Docs:** https://leafletjs.com/reference.html
- **React-Leaflet:** https://react-leaflet.js.org/
- **TailwindCSS:** https://tailwindcss.com/docs
- **Vite:** https://vitejs.dev/guide/

---

**Ready to start developing!** Run `./start.sh` to launch the application.
