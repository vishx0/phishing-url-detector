from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
import joblib
import os
import sys
import pandas as pd
from datetime import datetime
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from feature_extraction.pipeline import extract_features_batch
import numpy as np

from ml.train import add_feedback_to_dataset, train_model
from api.routes.auth import get_current_user

router = APIRouter()

# Feedback storage (in production, use a database)
feedback_storage = []

# Mock retraining status
retraining_status = {"status": "idle", "last_retrain": None}

class FeedbackRequest(BaseModel):
    url: str
    predicted_is_phishing: bool
    actual_is_phishing: bool
    phishing_probability: float
    user_comment: str = ""

class FeedbackResponse(BaseModel):
    message: str
    feedback_id: int

@router.post("/retrain/", dependencies=[Depends(get_current_user)])
def trigger_retraining():
    """
    Apply feedback to the dataset and trigger model retraining.
    """
    print("Retraining triggered...")
    global feedback_storage
    
    if not feedback_storage:
        raise HTTPException(status_code=400, detail="No feedback data available for retraining.")
    
    try:
        retraining_status["status"] = "processing"
        
        # Apply all feedback to the dataset
        for f in feedback_storage:
            add_feedback_to_dataset(f["url"], f["actual_is_phishing"])
            
        # Run retraining
        train_model()
        
        # Clear feedback storage
        feedback_storage = []
        
        retraining_status["status"] = "idle"
        retraining_status["last_retrain"] = datetime.now().isoformat()
        
        return {"message": "Model retraining successful", "timestamp": retraining_status["last_retrain"]}
    
    except Exception as e:
        retraining_status["status"] = "error"
        raise HTTPException(status_code=500, detail=f"Retraining error: {str(e)}")

@router.post("/", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    try:
        # Create feedback entry
        feedback_entry = {
            "id": len(feedback_storage) + 1,
            "url": request.url,
            "predicted_is_phishing": request.predicted_is_phishing,
            "actual_is_phishing": request.actual_is_phishing,
            "phishing_probability": request.phishing_probability,
            "user_comment": request.user_comment,
            "timestamp": datetime.now().isoformat(),
            "is_correct": request.predicted_is_phishing == request.actual_is_phishing
        }
        
        # Store feedback
        feedback_storage.append(feedback_entry)
        
        return FeedbackResponse(
            message="Feedback submitted successfully",
            feedback_id=feedback_entry["id"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Feedback error: {str(e)}")

@router.get("/")
async def get_feedback():
    """Get all feedback entries"""
    return {"feedback": feedback_storage, "count": len(feedback_storage)}

@router.get("/stats")
async def get_feedback_stats():
    """Get feedback statistics"""
    if not feedback_storage:
        return {"message": "No feedback available"}
    
    total = len(feedback_storage)
    correct = sum(1 for f in feedback_storage if f["is_correct"])
    accuracy = correct / total if total > 0 else 0
    
    # Calculate false positives and false negatives
    false_positives = sum(1 for f in feedback_storage 
                         if f["predicted_is_phishing"] and not f["actual_is_phishing"])
    false_negatives = sum(1 for f in feedback_storage 
                         if not f["predicted_is_phishing"] and f["actual_is_phishing"])
    
    return {
        "total_feedback": total,
        "correct_predictions": correct,
        "accuracy": round(accuracy, 4),
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "precision": round((total - false_positives) / total if total > 0 else 0, 4),
        "recall": round((total - false_negatives) / total if total > 0 else 0, 4)
    }
