from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from datetime import datetime
from app.database import Base

# 1. Existing Feedback Table (Mapping to your SQL schema)
class RawFeedback(Base):
    __tablename__ = "feedback"

    feedback_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer)
    feedback_text = Column(Text, nullable=False)
    feedback_source = Column(String(50))
    created_date = Column(DateTime, default=datetime.now)

# 2. Existing Analysis Table (Mapping to your SQL schema)
class FeedbackEntry(Base):
    __tablename__ = "feedback_analysis"

    analysis_id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedback.feedback_id"))
    
    sentiment = Column(String(20))
    confidence = Column(Float)
    issue_category = Column(String(50))
    priority = Column(String(20))
    recommended_action = Column(String(255))
    analyzed_at = Column(DateTime, default=datetime.now)
