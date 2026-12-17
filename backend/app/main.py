
from fastapi import FastAPI
from app.api.routes import document
from app.api.routes import client, engagement
from app.api.routes import invoice
app = FastAPI(
    title="AuditFlow AI",
    description="AI-powered Audit Engagement Assistant",
    version="1.0.0"
)

app.include_router(client.router)
app.include_router(engagement.router)
app.include_router(document.router)
app.include_router(invoice.router)

@app.get("/")
def root():
    return {
        "message": "Welcome to AuditFlow AI",
        "status": "running"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}