from fastapi import FastAPI

app = FastAPI(title="LineBench API")

@app.get("/api/health")
def health():
    return {"status": "ok"}
