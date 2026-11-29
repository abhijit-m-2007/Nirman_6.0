from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from app.db.database import Base

class Citizen(Base):
    __tablename__ = "citizens"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

class Official(Base):
    __tablename__ = "officials"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True, index=True)
    reporter_username = Column(String, nullable=False)
    role = Column(String, nullable=False)
    description = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    risk_level = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    issued_by = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class SMSBroadcast(Base):
    __tablename__ = "sms_broadcasts"
    id = Column(Integer, primary_key=True, index=True)
    broadcast_id = Column(String, index=True, nullable=False)
    location_name = Column(String, nullable=True)
    state = Column(String, nullable=True)
    risk_level = Column(String, nullable=True)
    target_language = Column(String, nullable=False)
    original_message = Column(String, nullable=False)
    translated_message = Column(String, nullable=False)
    subscribers_reached = Column(Integer, default=1)
    gateway = Column(String, default="BhuRakshak Cell-Broadcast")
    created_at = Column(DateTime, default=datetime.utcnow)