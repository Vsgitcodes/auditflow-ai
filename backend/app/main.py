
from fastapi import FastAPI
from app.api.routes import document
from app.api.routes import client, engagement
from app.api.routes import invoice
from app.api.routes.chat import router as chat_router
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(
    title="AuditFlow AI",
    description="AI-powered Audit Engagement Assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(client.router)
app.include_router(engagement.router)
app.include_router(document.router)
app.include_router(invoice.router)
app.include_router(chat_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to AuditFlow AI",
        "status": "running"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}