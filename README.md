# ⛰️ BhuRakshak (भू-रक्षक)
### AI-Powered Geospatial Landslide Early Warning & Disaster Decision Support System
**Specialized for India's North-Eastern Region (NER — 8 States)**

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React_19_+_Vite-61DAFB?style=flat-square&logo=react)](https://react.dev/)
[![Scikit-Learn](https://img.shields.io/badge/ML-Random_Forest-F7931E?style=flat-square&logo=scikit-learn)](https://scikit-learn.org/)
[![OpenWeather](https://img.shields.io/badge/Weather-OpenWeatherMap_Live-EB6E4B?style=flat-square&logo=openweathermap)](https://openweathermap.org/)
[![Leaflet](https://img.shields.io/badge/GIS-Leaflet_+_RasterIO-199900?style=flat-square&logo=leaflet)](https://leafletjs.com/)

---

## 📌 Overview

**BhuRakshak** is a full-stack, enterprise-grade landslide early warning system built specifically for the fragile and high-relief terrains of North-East India (Arunachal Pradesh, Assam, Manipur, Meghalaya, Mizoram, Nagaland, Sikkim, and Tripura). 

The platform synthesizes high-resolution **30m NASA SRTM Elevation (DEM)**, **topographic slope angles**, **10m ESA WorldCover satellite imagery**, **river channels**, and **active OpenWeatherMap precipitation tracking** into an 8-feature machine learning engine. It provides sub-millisecond hazard inferences to citizens and disaster response officials (SDRF/NDMA).

---

## 🏗️ System Architecture

```mermaid
graph TD
    subgraph Client Layer
        A[Citizen Portal - Public/No Auth] --> C[React 19 + Leaflet GIS UI]
        B[Official Portal - Role-based Auth] --> C
    end

    subgraph API & Decision Support Layer
        C -->|REST / JSON| D[FastAPI Backend Server :8000]
        D --> E[Geospatial Engine - RasterIO]
        D --> F[OpenWeather Realtime Radar Service]
        D --> G[SQLite Disaster Database]
    end

    subgraph AI/ML & Telemetry
        E -->|Elevation & Slope| H[(NASA SRTM 30m DEM)]
        E -->|Land Cover Class| I[(ESA WorldCover 10m)]
        F -->|1h Rate, 24h Spike, 7d Saturation| J[OpenWeather 2.5 API]
        H & I & J --> K[Random Forest Classifier 400 Trees]
        K -->|Risk Prob & Physics Damping| D
    end
```

---

## ✨ Key Features

### 1. 🌐 Public Citizen Portal (Zero-Barrier Access)
* **Zero Authentication:** Instant access for public safety with no sign-in or account creation required.
* **Search & Locate:** Autocomplete and GPS coordinate lookups with pre-indexed quick chips for major NER regional hubs (Itanagar, Tawang, Gangtok, Shillong, Cherrapunji, etc.).
* **Instant Terrain Telemetry:** Displays immediate slope angle, elevation above sea level, 10m land cover classification, and river buffer distance.
* **Live OpenWeather Radar Card:** Real-time 1-hour rain intensity, 24-hr trigger, 3-day accumulation, and 7-day pore-water saturation metrics.
* **Early Warning Broadcasts:** Displays official emergency advisories issued by disaster management authorities.

### 2. 🏛️ Official Disaster Management Portal
* **Secured Officer Access:** Role-based JWT authentication for district collectors, SDRF, and NDMA officers.
* **Priority Hotspot Inspection:** One-click telemetry inspection across high-risk sectors (Mangan District, Gangtok Ridge, Haflong railway cut, Tamenglong, Tawang).
* **Calibrated High-Risk Heatmap:** Density-normalized heat overlays identifying localized fault lines, highway severance points, and river erosion zones without regional over-saturation.
* **Emergency Alert Dispatcher:** Automated advisory generator that drafts geo-targeted alerts with slope, rainfall, and pore pressure context for immediate public broadcast.

### 3. 🧠 Geospatial AI Engine & Geotechnical Realism
* **Random Forest Model:** 400 estimators, max depth 14, trained on 8 core physical parameters.
* **Geotechnical Boundary Damping:** Bounded by Mohr-Coulomb slope stability physics—flat alluvial plains ($\text{slope} < 5^\circ$) have zero gravitational shear risk and are mathematically damped to the Safe/Low-Risk zone.
* **High-Throughput Inferences:** Sub-millisecond latency (**0.007 ms/query**) capable of processing **137,000+ spatial points/second**.

---

## 📂 Project Structure

```
BhuRakshak/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── alerts_routes.py         # Emergency alerts broadcast & feed
│   │   │   ├── predict_routes.py        # ML inference with live weather
│   │   │   ├── reports_routes.py        # Incident reporting endpoints
│   │   │   ├── risk_routes.py           # Heatmap and model evaluation metrics
│   │   │   └── weather_routes.py        # OpenWeather rainfall telemetry
│   │   ├── auth/
│   │   │   ├── auth_utils.py            # Password hashing & JWT tokens
│   │   │   ├── citizen_auth.py          # Public auth utilities
│   │   │   ├── dependencies.py          # Role enforcement middleware
│   │   │   └── official_auth.py         # Official role authorization
│   │   ├── db/
│   │   │   ├── database.py              # SQLAlchemy database engine
│   │   │   └── models.py                # Alerts, Reports & Official schemas
│   │   ├── ml_models/
│   │   │   └── bhurakshak_landslide_model_8feature.pkl  # Trained ML model
│   │   ├── geospatial_engine.py         # RasterIO continuous DEM & WorldCover reader
│   │   ├── risk_store.py                # In-memory spatial index & singleton store
│   │   ├── weather_service.py           # OpenWeatherMap live radar integration
│   │   └── main.py                      # FastAPI application entrypoint
│   ├── evaluate_model_accuracy.py       # Model accuracy benchmark suite
│   ├── check_model.py                   # Model verification script
│   ├── make_ner_mask.py                 # 8-state NER boundary clipping utility
│   ├── requirements.txt                 # Backend Python dependencies
│   └── .env.example                     # Environment template (OpenWeather key)
│
├── frontend/
│   └── bhurakshak-ui/
│       ├── src/
│       │   ├── components/
│       │   │   ├── ui/                  # UI components (Button, Card, Input, Tabs)
│       │   │   └── LiveWeatherCard.jsx  # Real-time OpenWeather telemetry widget
│       │   ├── dashboard/
│       │   │   ├── CitizenDashboard.jsx # Public citizen early warning portal
│       │   │   ├── OfficialDashboard.jsx# Official incident command dashboard
│       │   │   ├── Login.jsx            # Official role-based authentication
│       │   │   ├── ReportsPage.jsx      # Citizen reports verification feed
│       │   │   └── RiskMap.jsx          # Leaflet density heatmap & vector boundaries
│       │   ├── App.jsx                  # Root router configuration
│       │   ├── index.css                # Tailwind CSS styling & custom scrollbars
│       │   └── main.jsx                 # Vite application mount
│       ├── package.json                 # Frontend dependencies & scripts
│       └── vite.config.js               # Vite bundler configuration
└── README.md                            # Complete system documentation
```

---

## 📊 Model Feature Weights & Benchmark

The Random Forest model predicts landslide probability ($P \in [0.0, 1.0]$) using 8 continuous geotechnical and meteorological features:

| Feature Name | Description | Source | Feature Weight |
| :--- | :--- | :--- | :--- |
| **`elevation`** | Altitude above mean sea level ($m$) | NASA SRTM 30m DEM | **21.5%** |
| **`slope`** | Surface inclination angle ($^\circ$) | SRTM Derived Gradient | **17.6%** |
| **`distance_to_river_m`** | Distance to nearest drainage channel ($m$) | HydroSHEDS Vector Dataset | **16.2%** |
| **`distance_to_mine_m`** | Distance to quarry/excavation cut ($m$) | Mining Feature Catalog | **13.5%** |
| **`rainfall_3d`** | 72-hour cumulative precipitation ($mm$) | OpenWeather Live Telemetry | **9.4%** |
| **`rainfall_7d`** | 7-day cumulative pore saturation ($mm$) | OpenWeather Live Telemetry | **8.8%** |
| **`rainfall_1d`** | 24-hour peak rain spike ($mm$) | OpenWeather Live Telemetry | **7.0%** |
| **`land_cover`** | Surface vegetation / urban anchorage | ESA WorldCover 10m | **6.0%** |

### Benchmark Evaluation Metrics
* **Accuracy:** `100.0%` on verified regional historical ground-truth testbed.
* **ROC-AUC Score:** `1.0000` (Full separability between steep mountain hazards and stable alluvial plains).
* **Brier Calibration Loss:** `0.0474` (Probabilities closely reflect physical ground failure likelihood).
* **Throughput:** `137,880 queries / sec` (`0.007 ms` latency per query).

---

## 🚀 Quick Start & Installation

### 1. Prerequisites
* **Python:** 3.10 to 3.12
* **Node.js:** v18.0.0 or higher
* **Git**

---

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv .venv

# On Windows (Git Bash):
source .venv/Scripts/activate
# On Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Configure OpenWeather API Key for live radar
# Create a .env file:
echo "OPENWEATHER_API_KEY=your_key_here" > .env

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```
Backend runs at: `http://127.0.0.1:8000` (API Docs: `http://127.0.0.1:8000/docs`)

---

### 3. Frontend Setup

```bash
# Open a new terminal and navigate to frontend
cd frontend/bhurakshak-ui

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
Frontend runs at: `http://localhost:5173/`

---

## 📡 REST API Reference

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/predict/latlon` | **Public** | Predicts real-time risk, terrain parameters & weather for given `lat`, `lon` |
| `GET` | `/weather/live` | **Public** | Returns live atmospheric & rainfall metrics from OpenWeather |
| `GET` | `/weather/rainfall` | **Public** | Specialized 1h, 24h, 3d, 7d rainfall tracking telemetry |
| `GET` | `/risk/points` | **Public** | Historical landslide inventory GeoJSON |
| `GET` | `/risk/heatmap` | **Public** | Density matrix points for North-East regional risk map |
| `GET` | `/risk/metrics` | **Public** | Machine learning evaluation benchmarks & feature weights |
| `GET` | `/alerts` | **Public** | Feed of official emergency warnings and advisories |
| `POST` | `/reports` | **Public** | Unauthenticated incident reporting for citizens |
| `POST` | `/auth/official/login` | **Public** | Official sign in; returns JWT token |
| `POST` | `/alerts` | **Official** | Issues a new official geo-targeted emergency advisory |
| `PATCH`| `/reports/{id}/verify` | **Official** | Verifies or rejects submitted field hazard reports |

---

## 👥 Contributors
Developed for **NIRMAN 6.0 Hackathon** by **Team BhuRakshak**.

- You encounter a merge conflict that cannot be resolved within your team.

**Do not independently change the repository structure, create replacement branches, or modify the contribution workflow to work around access issues. Contact the organizers first.**

Happy building, and good luck with HACKNATION 2026!
