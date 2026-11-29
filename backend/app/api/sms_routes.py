import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.database import get_db
from app.db.models import SMSBroadcast, Alert
from app.translation_service import detect_state_and_language, translate_with_groq
from app.sms_service import (
    dispatch_emergency_broadcast,
    load_emergency_subscribers,
    save_subscriber_to_dataset
)

logger = logging.getLogger("bhurakshak.sms_routes")
router = APIRouter(prefix="/sms", tags=["sms"])


class LanguageDetectRequest(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_name: Optional[str] = None


class TranslateRequest(BaseModel):
    text: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_name: Optional[str] = "North-East Region"
    target_language: Optional[str] = None
    risk_level: Optional[str] = "HIGH"


class SMSBroadcastRequest(BaseModel):
    title: Optional[str] = "LANDSLIDE WARNING"
    message: str
    location_name: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    risk_level: Optional[str] = "HIGH"
    target_language: Optional[str] = None
    phone_numbers: Optional[List[str]] = None


@router.post("/detect-language")
def api_detect_language(data: LanguageDetectRequest):
    """
    Detect North-East India state and localized native language from coordinates or location name.
    """
    detection = detect_state_and_language(
        lat=data.latitude,
        lon=data.longitude,
        location_name=data.location_name
    )
    return {
        "status": "success",
        "state": detection["state"],
        "primary_language": detection["primary_language"],
        "native_name": detection["native_name"],
        "secondary_language": detection.get("secondary_language"),
        "coordinates": {"lat": data.latitude, "lon": data.longitude},
    }


@router.post("/translate")
def api_translate(data: TranslateRequest):
    """
    Multilingual translation using Groq API (Llama 3.1 8B Instant).
    Detects regional native language from geolocation if not specified.
    """
    state_info = detect_state_and_language(
        lat=data.latitude,
        lon=data.longitude,
        location_name=data.location_name
    )
    target_lang = data.target_language or state_info["primary_language"]

    trans_result = translate_with_groq(
        text=data.text,
        target_language=target_lang,
        location_name=data.location_name or state_info["state"],
        risk_level=data.risk_level or "HIGH"
    )

    return {
        "status": "success",
        "original_text": data.text,
        "translated_text": trans_result["translated_text"],
        "target_language": trans_result["target_language"],
        "native_script_name": state_info["native_name"],
        "state_detected": state_info["state"],
        "engine": trans_result["engine"],
        "is_live_ai": trans_result["is_live_ai"],
    }


@router.post("/broadcast")
def api_broadcast_sms(
    data: SMSBroadcastRequest,
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(None)
):
    """
    End-to-end Emergency SMS Automation:
    1. Detects state & native language via coordinates/location name.
    2. Translates advisory to the local script using Groq Llama 3 AI.
    3. Transmits bilingual SMS alert via Twilio / Fast2SMS / Disaster Cell-Broadcast.
    4. Logs broadcast in database and synchronizes with system alerts.
    """
    # 1. Geolocation detection
    geo_info = detect_state_and_language(
        lat=data.latitude,
        lon=data.longitude,
        location_name=data.location_name
    )
    state_name = geo_info["state"]
    target_lang = data.target_language or geo_info["primary_language"]

    # 2. Multilingual AI translation via Groq
    trans_res = translate_with_groq(
        text=data.message,
        target_language=target_lang,
        location_name=data.location_name,
        risk_level=data.risk_level or "HIGH"
    )
    translated_text = trans_res["translated_text"]

    # 3. Transmit Emergency SMS Dispatch
    dispatch_res = dispatch_emergency_broadcast(
        title=data.title or f"EMERGENCY LANDSLIDE ADVISORY: {data.location_name}",
        english_message=data.message,
        translated_message=translated_text,
        location_name=data.location_name,
        state=state_name,
        native_lang=f"{target_lang} ({geo_info['native_name']})",
        risk_level=data.risk_level or "HIGH",
        phone_numbers=data.phone_numbers
    )

    # 4. Save to SMS Broadcasts DB
    try:
        sms_log = SMSBroadcast(
            broadcast_id=dispatch_res["broadcast_id"],
            location_name=data.location_name,
            state=state_name,
            risk_level=data.risk_level,
            target_language=target_lang,
            original_message=data.message,
            translated_message=translated_text,
            subscribers_reached=dispatch_res["subscribers_reached"],
            gateway=dispatch_res["gateway"]
        )
        db.add(sms_log)

        # Also push to main alerts feed so citizens see it immediately
        alert = Alert(
            title=f"🚨 SMS BROADCAST: {data.location_name} [{data.risk_level} RISK]",
            message=f"{data.message} | 🌐 {target_lang}: {translated_text}",
            risk_level=data.risk_level,
            latitude=data.latitude,
            longitude=data.longitude,
            issued_by="BhuRakshak Automated SMS Gateway"
        )
        db.add(alert)
        db.commit()
        db.refresh(sms_log)
    except Exception as exc:
        logger.error(f"Failed to persist SMS record: {exc}")
        db.rollback()

    return {
        "status": "success",
        "dispatch": dispatch_res,
        "ai_translation": trans_res,
        "state_info": geo_info,
    }


@router.get("/logs")
def list_sms_logs(db: Session = Depends(get_db)):
    """
    Retrieve historical SMS broadcasts dispatched across North-East India.
    """
    logs = db.query(SMSBroadcast).order_by(SMSBroadcast.created_at.desc()).limit(50).all()
    return [
        {
            "id": log.id,
            "broadcast_id": log.broadcast_id,
            "location_name": log.location_name,
            "state": log.state,
            "risk_level": log.risk_level,
            "target_language": log.target_language,
            "original_message": log.original_message,
            "translated_message": log.translated_message,
            "subscribers_reached": log.subscribers_reached,
            "gateway": log.gateway,
            "created_at": log.created_at.strftime("%Y-%m-%d %H:%M:%S") if log.created_at else None
        }
        for log in logs
    ]


class SubscriberCreateRequest(BaseModel):
    name: str
    phone: str
    location: Optional[str] = "All NER Sectors"
    state: Optional[str] = "All"
    role: Optional[str] = "Citizen Subscriber"


@router.get("/subscribers")
def get_subscribers():
    """
    Get all registered emergency contact phone numbers from the dataset.
    """
    return load_emergency_subscribers()


@router.post("/subscribers")
def register_subscriber(data: SubscriberCreateRequest):
    """
    Add or update a phone number in the emergency alert contacts dataset.
    """
    saved = save_subscriber_to_dataset(
        name=data.name,
        phone=data.phone,
        location=data.location or "All NER Sectors",
        state=data.state or "All",
        role=data.role or "Citizen Subscriber"
    )
    return {"status": "success", "subscriber": saved}

