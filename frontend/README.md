# MineExplorer Frontend

Interactive web interface for WA Critical Minerals Prospectivity Mapping Platform.

## 🚀 Features

- **Interactive Map Visualization** - Leaflet-based mapping with drill hole locations
- **Multi-Layer Support** - Toggle between drill holes, prospectivity heatmaps, faults, tenements, geology, and geophysics
- **Advanced Filtering** - Filter by commodity, grade range, date, and operator
- **Real-time Statistics** - Live data statistics and analytics
- **Responsive Design** - Works on desktop and tablet devices
- **Export Capabilities** - Export map data as GeoJSON

## 🛠️ Technology Stack 

All components are **100% open source**:

- **React 18** - UI framework
- **Vite** - Build tool and dev server
- **Leaflet** - Interactive mapping library (fully open source alternative to Mapbox)
- **React-Leaflet** - React components for Leaflet
- **Leaflet.heat** - Heatmap layer for prospectivity visualization
- **Recharts** - Data visualization and charting
- **TailwindCSS** - Utility-first CSS framework
- **Lucide React** - Beautiful open source icons
- **Axios** - HTTP client for API calls

## 📦 Installation

### Prerequisites

- Node.js 18+ and npm
- Backend API running (or use mock data)

### Setup

1. **Install dependencies:**

```bash
cd frontend
npm install
```

2. **Configure environment:**

```bash
cp .env.example .env
```

Edit `.env` to configure your backend API URL:

```env
VITE_API_URL=http://localhost:8080
VITE_DEFAULT_LAT=-30.0
VITE_DEFAULT_LNG=120.0
VITE_DEFAULT_ZOOM=6
```

3. **Start development server:**

```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## 🏗️ Build for Production

```bash
npm run build
```

Built files will be in the `dist/` directory.

Preview production build:

```bash
npm run preview
```

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/        # React components
│   │   ├── Header.jsx     # App header
│   │   ├── Sidebar.jsx    # Layer controls & filters
│   │   ├── MapView.jsx    # Main map component
│   │   ├── Legend.jsx     # Map legend
│   │   └── HeatmapLayer.jsx # Prospectivity heatmap
│   ├── utils/             # Utilities
│   │   ├── api.js         # API client with mock data fallback
│   │   └── helpers.js     # Helper functions
│   ├── App.jsx            # Main app component
│   ├── main.jsx           # App entry point
│   └── index.css          # Global styles
├── index.html             # HTML template
├── vite.config.js         # Vite configuration
├── tailwind.config.js     # Tailwind CSS config
└── package.json           # Dependencies
```

## 🗺️ Map Layers

### Available Layers

1. **Drill Holes** - Mineral exploration drill sites
   - Color-coded by lithium grade
   - Size reflects grade concentration
   - Click for detailed information

2. **Prospectivity Heatmap** - ML-predicted target zones
   - Blue (low) → Red (high) gradient
   - Based on ensemble ML models

3. **Geological Faults** - GSWA fault lines (coming soon)
4. **Mining Tenements** - Active mining leases (coming soon)
5. **Bedrock Geology** - Lithology units (coming soon)
6. **Geophysical Data** - Magnetic & gravity (coming soon)

## 🔧 Development

### Mock Data Mode

The application includes mock data generation for development without a backend:

```javascript
// In src/utils/api.js
// Automatically falls back to mock data if backend is unavailable
```

Mock data includes:
- 150 drill holes with realistic locations in WA
- Random commodities (Lithium, REE, Gold, Copper, Nickel)
- Grades, depths, and operators
- 100 prospectivity grid points

### API Endpoints

When backend is available, the following endpoints are used:

- `GET /api/drill-holes` - Fetch drill holes with filters
- `GET /api/prospectivity` - Fetch prospectivity heatmap data
- `GET /api/drill-targets` - Fetch ranked drill targets
- `GET /api/model-info` - Fetch ML model information
- `GET /api/statistics` - Fetch data statistics

## 🎨 Customization

### Map Styling

Edit `src/index.css` to customize the map appearance:

```css
.leaflet-container {
  background: #1e293b; /* Dark theme */
}
```

### Color Schemes

Drill hole colors are defined in `MapView.jsx`:

```javascript
const getMarkerColor = (grade_li) => {
  if (grade_li > 1.5) return '#dc2626'; // High grade
  if (grade_li > 1.0) return '#f59e0b'; // Medium
  if (grade_li > 0.5) return '#eab308'; // Low-medium
  return '#3b82f6';                      // Low
};
```

### Layer Configuration

Add or modify layers in `Sidebar.jsx`:

```javascript
const layerConfig = [
  { 
    key: 'customLayer', 
    label: 'Custom Layer', 
    color: '#00ff00', 
    description: 'My custom layer' 
  },
  // ... more layers
];
```

## 📊 Data Filtering

Available filters:

- **Grade Range** - Min/max lithium grade (%)
- **Commodities** - Multi-select commodity filter
- **Date Range** - Filter by drilling date (coming soon)
- **Operators** - Filter by exploration company (coming soon)

## 🚢 Deployment

### Docker Deployment

```dockerfile
FROM node:18-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

Build and run:

```bash
docker build -t mineexplorer-frontend .
docker run -p 80:80 mineexplorer-frontend
```

### Google Cloud Run

```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/mineexplorer-frontend

# Deploy
gcloud run deploy mineexplorer-frontend \
  --image gcr.io/PROJECT_ID/mineexplorer-frontend \
  --platform managed \
  --region australia-southeast1 \
  --allow-unauthenticated
```

## 🐛 Troubleshooting

### Leaflet Markers Not Showing

If markers don't appear, check that Leaflet CSS is loaded:

```html
<!-- In index.html -->
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
```

### CORS Errors

If you see CORS errors, configure your backend to allow requests from `http://localhost:3000`, or use the Vite proxy in `vite.config.js`.

### Map Not Rendering

Check browser console for errors. Ensure:
- Leaflet CSS is loaded
- Map container has explicit height
- Data format matches expected structure

## 📈 Performance

- Uses React.memo and useMemo for optimization
- Renders up to 10,000 drill holes smoothly
- Heatmap uses efficient WebGL rendering
- Lazy loading for large datasets

## 🔐 Security

- No API keys required (fully open source stack)
- CORS configured for local development
- Environment variables for sensitive config
- CSP headers recommended for production

## 📄 License

MIT License - see project root LICENSE file

## 🤝 Contributing

Contributions welcome! Please follow the project coding standards.

## 📞 Support

For issues or questions, please create a GitHub issue in the main project repository.

---

**Built with ❤️ for the Australian mining exploration community**
