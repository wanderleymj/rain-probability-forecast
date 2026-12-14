# Rain Probability Forecast

![Java](https://img.shields.io/badge/Java-21_LTS-ED8B00?style=flat-square&logo=openjdk&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring_Boot-4.2.0-6DB33F?style=flat-square&logo=springboot&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?style=flat-square&logo=react&logoColor=black)

A decoupled monorepo for estimating hourly rainfall probability by combining historical meteorological data from **IDEAM**, a trained Machine Learning inference service, and real-time weather forecasts.

---

## System Architecture

```mermaid
flowchart LR
    UI["Frontend Client<br/>React + Vite (:5173)"] -->|REST / JSON| API["Backend Orchestrator<br/>Spring Boot (:8081)"]
    API -->|Inference Request| ML["ML Inference Service<br/>FastAPI (:8000)"]
    API -->|Forecast Data| EXT["External Weather API"]
```

---

## Repository Structure

| Module / Directory | Stack / Format | Default Port | Description |
| :--- | :--- | :---: | :--- |
| [`ml-pipeline/`](./ml-pipeline/README.md) | Python, FastAPI, Scikit-learn | `8000` | Data engineering (IDEAM ETL), model training, and hourly rain inference API. |
| [`backend/`](./backend/README.md) | Java 21, Spring Boot 4.2.0 | `8081` | Orchestrator REST API handling external weather data, validation, and ML queries. |
| [`frontend/`](./frontend/) | React, Vite, TypeScript, Tailwind | `5173` | Single-page web client displaying hourly precipitation probability and weather context. |
| [`docs/`](./docs/) | Markdown | — | Architecture decision records, IDEAM data dictionary, and API contracts. |
| [`.github/`](./.github/) | YAML / Markdown | — | Issue and Pull Request templates for collaborative Scrum workflow. |

---

## Project Status

- [x] Monorepo initialization and collaboration templates
- [x] `ml-pipeline/` skeleton and FastAPI health check
- [x] `backend/` Spring Boot 4.2.0 skeleton and `/api/v1/health` endpoint
- [ ] `frontend/` React + Vite + TypeScript + Tailwind skeleton
- [ ] IDEAM exploratory data analysis, ETL pipeline, and model training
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
   * **Frontend:** Setup guide coming soon in Issue #3.
