# Rain Probability Forecast

Monorepo to estimate hourly rain probability using historical IDEAM meteorological data, a trained machine learning model, and current weather data from Open-Meteo.

## Architecture Overview

- **`ml-pipeline/`**: Data engineering (cleaning/ETL on IDEAM data), model exploration and training, and inference service (FastAPI).
- **`backend/`**: Spring Boot API orchestrating requests to Open-Meteo and the ML prediction service.
- **`frontend/`**: Web client (React or Angular, to be selected in early sprint) displaying hourly rain probability and context.
- **`docs/`**: Architecture notes, IDEAM data dictionary/assumptions, and API contracts.
- **`.github/`**: Issue and pull request templates for team collaboration.

## Project Status

Initial repository setup and Scrum workflow in progress.

## Local Setup

1. Copy `.env.example` to `.env` and fill in local values if needed.
2. Set up each service inside its respective folder (`ml-pipeline/`, `backend/`, `frontend/`).