# Rain Probability Forecast

![Java](https://img.shields.io/badge/Java-21_LTS-ED8B00?style=flat-square&logo=openjdk&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring_Boot-4.2.0-6DB33F?style=flat-square&logo=springboot&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?style=flat-square&logo=react&logoColor=black)

A decoupled monorepo for short-term (1–3 hour) rainfall probability prediction in Valledupar by combining historical meteorological datasets from **Open-Meteo**, a calibrated Machine Learning inference service, and real-time weather forecasts.

---

## System Architecture

```mermaid
flowchart LR
  UI["Frontend Client<br/>React + Vite (:5173)"] -->|REST / JSON| API["Backend Orchestrator<br/>Spring Boot (:8081)"]
  API -->|Inference Request| ML["ML Inference Service<br/>FastAPI (:8000)"]
  API -->|Forecast Data| EXT["Open-Meteo API"]
```

---

## Repository Structure

| Module / Directory | Stack / Format | Default Port | Description |
| :--- | :--- | :--- | :--- |
| [`ml-pipeline/`](./ml-pipeline/README.md) | Python, FastAPI, Scikit-learn | `8000` | Historical data ingestion (Open-Meteo), model training, and short-term rain inference API. |
| [`backend/`](./backend/README.md) | Java 21, Spring Boot 4.2.0 | `8081` | Orchestrator REST API handling external weather data, caching, validation, and ML queries. |
| [`frontend/`](./frontend/README.md) | React, Vite, TypeScript, Tailwind | `5173` | Single-page web client displaying short-term precipitation probability and weather context. |
| [`docs/`](./docs/) | Markdown | — | Architecture decisions, Open-Meteo data dictionary, and API contracts. |
| [`.github/`](./.github/) | YAML / Markdown | — | Issue and Pull Request templates for collaborative workflow. |

---

## Project Status

- [x] Monorepo initialization and collaboration templates
- [x] `ml-pipeline/` skeleton and FastAPI health check
- [x] `backend/` Spring Boot 4.2.0 skeleton and `/api/v1/health` endpoint
- [x] `frontend/` React + Vite + TypeScript + Tailwind skeleton
- [ ] Open-Meteo historical data ingestion, feature engineering, and model training
- [ ] End-to-end weather forecast and ML inference integration

---

## Local Setup

1. **Clone the repository and configure environment variables:**
   ```bash
   git clone [https://github.com/wanderleymj/rain-probability-forecast.git](https://github.com/wanderleymj/rain-probability-forecast.git)
   cd rain-probability-forecast
   cp .env.example .env
   ```

2. **Start each microservice independently:**
   * **ML Pipeline:** Follow the setup instructions in [`ml-pipeline/README.md`](./ml-pipeline/README.md) (runs on `http://127.0.0.1:8000`).
   * **Backend API:** Follow the setup instructions in [`backend/README.md`](./backend/README.md) (runs on `http://localhost:8081`).
   * **Frontend:** Follow the setup instructions in [`frontend/README.md`](./frontend/README.md) (runs on `http://localhost:5173`).