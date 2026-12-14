# Backend — Orchestrator REST API

Microservice built with **Java 21** and **Spring Boot 4.2.0** responsible for orchestrating meteorological data retrieval, validating frontend requests, and querying the Machine Learning inference service (`ml-pipeline`).

## Prerequisites

* **JDK 21 (LTS)** installed and configured in `JAVA_HOME`.
* No global Maven installation is required (the project includes the Maven Wrapper `./mvnw` / `mvnw.cmd`).

## Layered Architecture

The source code resides under `src/main/java/com/rainforecast/backend/` organized by responsibility:

* `controller/`: Public REST endpoints (`/api/v1/...`), HTTP status handling, and input validation.
* `service/`: Business logic and orchestration between weather data sources and the ML service.
* `client/`: HTTP clients for communicating with external weather APIs and the `ml-pipeline` microservice.
* `dto/`: Data Transfer Objects defining the JSON contracts for requests and responses.

## Local Development Setup

1. Ensure your terminal session is using **Java 21**:
   ```bash
   java -version
   ```

2. Start the server from the `backend/` directory using the Maven Wrapper:
   * **Git Bash / Linux / macOS:**
     ```bash
     ./mvnw spring-boot:run
     ```
   * **Windows CMD / PowerShell:**
     ```powershell
     mvnw.cmd spring-boot:run
     ```

3. The service listens on port **`8081`** by default (configurable via the `SERVER_PORT` environment variable).

## Available Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Verifies that the REST API is up and running (`200 OK`). |
| `GET` | `/actuator/health` | Standard Spring Boot Actuator health monitoring endpoint. |