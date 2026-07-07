from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from api.routes import predict, explain, feedback, batch, auth
from api.routes.auth import get_current_user

app = FastAPI(
    title="Phishing URL Detector API",
    description="API for detecting phishing URLs using machine learning",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(predict.router, prefix="/api/predict", tags=["prediction"], dependencies=[Depends(get_current_user)])
app.include_router(explain.router, prefix="/api/explain", tags=["explanation"], dependencies=[Depends(get_current_user)])
app.include_router(feedback.router, prefix="/api/feedback", tags=["feedback"], dependencies=[Depends(get_current_user)])
app.include_router(batch.router, prefix="/api/batch", tags=["batch"], dependencies=[Depends(get_current_user)])

@app.get("/")
async def root():
    return {"message": "Phishing URL Detector API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}