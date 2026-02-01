from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import secrets

from app.schemas import FeedbackRequest
from app.database import SessionLocal, engine, Base, init_db
from app.models import FeedbackEntry, RawFeedback

from app.services.text_preprocessing import TextPreprocessor
from app.services.sentiment_model import SentimentModel
from app.services.issue_detector import IssueDetector
from app.services.priority_engine import PriorityEngine

# Initialize Database
init_db()

app = FastAPI(title="InsightLoop Feedback Analyzer")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Static Files
app.mount("/static", StaticFiles(directory="app/static", html=True), name="static")

# Services
preprocessor = TextPreprocessor()
model = SentimentModel()
issue_detector = IssueDetector()
priority_engine = PriorityEngine()

# Security
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# Generate a consistent key for this session or use a fixed one for demo
GENERATED_API_KEY = "insight-key-" + secrets.token_hex(4)
print(f"Generated API Key: {GENERATED_API_KEY}")

async def get_api_key(api_key: str = Security(api_key_header)):
    if api_key == GENERATED_API_KEY:
        return api_key
    raise HTTPException(status_code=403, detail="Invalid API Key")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from fastapi.responses import FileResponse

@app.get("/")
def read_root():
    return FileResponse("app/static/index.html")

@app.get("/api/get-key")
def get_key_info():

    """Helper to get the key for the frontend demo"""
    return {"key": GENERATED_API_KEY}

@app.get("/feedback/raw")
def get_raw_feedbacks(db: Session = Depends(get_db), api_key: str = Depends(get_api_key)):
    """Fetch unproccessed feedbacks from database"""
    try:
        # Check if is_processed column exists, if not, show all for now
        raw_items = db.query(RawFeedback).all()
        return [
            {
                "id": item.feedback_id,
                "feedback_text": item.feedback_text,
                "created_at": item.created_date.isoformat() if item.created_date else None
            } 
            for item in raw_items
        ]
    except Exception as e:
        print(f"Error in get_raw_feedbacks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/feedback/analyze-db/{feedback_id}")
def analyze_db_feedback(feedback_id: int, db: Session = Depends(get_db), api_key: str = Depends(get_api_key)):
    raw_item = db.query(RawFeedback).filter(RawFeedback.feedback_id == feedback_id).first()
    if not raw_item:
        raise HTTPException(status_code=404, detail="Feedback not found")
    
    # Analyze
    clean_text = preprocessor.clean_text(raw_item.feedback_text)
    sentiment, confidence = model.predict(raw_item.feedback_text)
    issue = issue_detector.detect(clean_text)
    priority = priority_engine.decide(sentiment, issue, raw_item.feedback_text)
    action = priority_engine.recommend_action(priority)

    # Save to Results (using your feedback_analysis table structure)
    db_entry = FeedbackEntry(
        feedback_id=raw_item.feedback_id,
        sentiment=sentiment,
        confidence=confidence,
        issue_category=issue,
        priority=priority,
        recommended_action=action
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)

    return {
        "id": db_entry.analysis_id,
        "original_text": raw_item.feedback_text,
        "sentiment": sentiment,
        "confidence": round(confidence, 2),
        "issue_category": issue,
        "priority": priority,
        "recommended_action": action
    }

@app.post("/feedback/analyze")
def analyze_feedback(request: FeedbackRequest, db: Session = Depends(get_db), api_key: str = Depends(get_api_key)):

    if not request.feedback_text.strip():
        raise HTTPException(status_code=400, detail="Feedback text is empty")

    # 1. Cleaning
    clean_text = preprocessor.clean_text(request.feedback_text)
    
    # 2. Sentiment (Now using TextBlob, expects text)
    sentiment, confidence = model.predict(request.feedback_text) 
    
    sentiment, confidence = model.predict(request.feedback_text)

    issue = issue_detector.detect(clean_text)

    # 4. Priority
    priority = priority_engine.decide(sentiment, issue, request.feedback_text) 
    
    # 5. Action
    action = priority_engine.recommend_action(priority)

    # Save to DB
    # For manual analyze, we first add to feedback table then analyze
    new_feedback = RawFeedback(feedback_text=request.feedback_text, feedback_source="Manual Web")
    db.add(new_feedback)
    db.commit()
    db.refresh(new_feedback)

    db_entry = FeedbackEntry(
        feedback_id=new_feedback.feedback_id,
        sentiment=sentiment,
        confidence=confidence,
        issue_category=issue,
        priority=priority,
        recommended_action=action
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)

    return {
        "id": db_entry.analysis_id,
        "sentiment": sentiment,
        "confidence": round(confidence, 2),
        "issue_category": issue,
        "priority": priority,
        "recommended_action": action,
        "db_status": "saved"
    }

@app.post("/feedback/submit-raw")
def submit_raw_feedback(request: FeedbackRequest, db: Session = Depends(get_db), api_key: str = Depends(get_api_key)):
    """Helper to push new feedback into the raw queue"""
    new_raw = RawFeedback(feedback_text=request.feedback_text, feedback_source="Direct Push")
    db.add(new_raw)
    db.commit()
    db.refresh(new_raw)
    return {"status": "success", "id": new_raw.feedback_id}
