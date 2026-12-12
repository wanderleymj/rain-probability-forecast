from fastapi import FastAPI

app = FastAPI(
    title="Rain Probability ML Service",
    description="Inference API for hourly rain probability prediction.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}