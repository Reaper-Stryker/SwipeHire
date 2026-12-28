from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

Base = declarative_base()

class SwipeAction(Base):
    __tablename__ = "swipe_actions"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    job_id = Column(Integer, nullable=False)
    action = Column(String(10), nullable=False)  # 'like' or 'pass'
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="swipe_actions")
    job = relationship("Job", back_populates="swipe_actions")
    
    __table_args__ = (
        UniqueConstraint("user_id", "job_id", name="uix_user_job_swipe"),
    )