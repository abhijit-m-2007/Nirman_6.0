import os
import logging
from typing import Dict, Any, Optional, Tuple
import requests
from dotenv import load_dotenv

ENV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv(ENV_PATH)
load_dotenv()

logger = logging.getLogger("bhurakshak.translation")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# North-East India state-to-language mapping
STATE_LANGUAGE_MAP = {
    "sikkim": {
        "primary": "Nepali",
        "native_name": "नेपाली",
        "secondary": "Hindi",
    },
    "assam": {
        "primary": "Assamese",
        "native_name": "অসমীয়া",
        "secondary": "Bengali",
    },
    "meghalaya": {
        "primary": "Khasi",
        "native_name": "Khasi",
        "secondary": "Garo",
    },
    "arunachal": {
        "primary": "Hindi",
        "native_name": "हिन्दी",
        "secondary": "English",
    },
    "manipur": {
        "primary": "Manipuri",
        "native_name": "মৈতৈলোন্ (Meiteilon)",
        "secondary": "English",
    },
    "mizoram": {
        "primary": "Mizo",
        "native_name": "Mizo ṭawng",
        "secondary": "English",
    },
    "nagaland": {
        "primary": "Nagamese",
        "native_name": "Nagamese / English",
        "secondary": "English",
    },
    "tripura": {
        "primary": "Bengali",
        "native_name": "বাংলা",
        "secondary": "Kokborok",
    },
}

# Offline emergency translation templates for North-East languages
OFFLINE_EMERGENCY_TEMPLATES = {
    "Nepali": "⚠️ पहिरो आपतकालीन चेतावनी ({risk}): {location} मा भारी वर्षा र माटो कमजोर भएकाले पहिरोको उच्च जोखिम छ। भीरपाखा र नदी किनारबाट टाढा रहनुहोस् र सुरक्षित स्थानमा जानुहोस्।",
    "Assamese": "⚠️ ভূমিস্খলন জৰুৰী সতৰ্কবাণী ({risk}): {location} ত নেৰানেপেৰা বৰষুণৰ বাবে পাহাৰ খহি পৰাৰ প্ৰবল সম্ভাৱনা আছে। পাহাৰীয়া পথ আৰু নদী কাষৰীয়া স্থানৰ পৰা আঁতৰি সুৰক্ষিত আশ্ৰয়লৈ যাওক।",
    "Bengali": "⚠️ ভূমিধস জরুরি সতর্কতা ({risk}): {location} এলাকায় প্রবল বৃষ্টিপাতের কারণে ভূমিধসের তীব্র আশঙ্কা রয়েছে। ঝুঁকিপূর্ণ পাহাড়ের ঢাল ও নদী তীরবর্তী স্থান ত্যাগ করে নিরাপদ স্থানে আশ্রয় নিন।",
    "Hindi": "⚠️ भूस्खलन आपातकालीन चेतावनी ({risk}): {location} में भारी बारिश और मिट्टी धंसने से गंभीर भूस्खलन का खतरा है। पहाड़ी ढलानों और नदी किनारों से दूर सुरक्षित स्थान पर जाएं।",
    "Mizo": "⚠️ Leimin Hlauthawng Alert ({risk}): {location} hmunah ruah sur nasat avangin leimin hlauhawm tak a awm. Tlang pang leh lui kam hnaih lo vin hmun him pan vat rawh u.",
    "Manipuri": "⚠️ ঈচিংনা চীং মাংবা চেবাউ ({risk}): {location} দা নোং কন্না চুবদগী চীং মাংবগী অকনবা অশোইবা লৈরে। চীং মপাং অমসুং তূরেল তোর্বান থাদোক্তুনা অশোইবা য়াওদবা মফমদা চৎলু।",
    "Khasi": "⚠️ Ka Jingma na ka jingkyllon khyndew ({risk}): Ha {location} ka lah ban don ka jingkyllon khyndew namar u slap jur. Sngewbha leit sha ki jaka kiba shngain.",
    "English": "⚠️ LANDSLIDE EMERGENCY ALERT ({risk}): High risk detected at {location}. Critical rainfall and ground saturation. Avoid steep hillside travel and move to safe designated shelters.",
}


NER_CITY_STATE_MAP = {
    "gangtok": "sikkim", "mangan": "sikkim", "namchi": "sikkim", "gezing": "sikkim", "pakyong": "sikkim",
    "guwahati": "assam", "haflong": "assam", "dima hasao": "assam", "silchar": "assam", "tezpur": "assam", "jorhat": "assam",
    "shillong": "meghalaya", "cherrapunji": "meghalaya", "sohra": "meghalaya", "tura": "meghalaya", "jowai": "meghalaya",
    "champhai": "mizoram", "aizawl": "mizoram", "lunglei": "mizoram", "serchhip": "mizoram", "kolasib": "mizoram",
    "kohima": "nagaland", "dimapur": "nagaland", "mokokchung": "nagaland", "mon": "nagaland", "tuensang": "nagaland",
    "imphal": "manipur", "tamenglong": "manipur", "churachandpur": "manipur", "ukhrul": "manipur",
    "itanagar": "arunachal", "tawang": "arunachal", "bomdila": "arunachal", "pasighat": "arunachal", "ziro": "arunachal",
    "agartala": "tripura", "dharmanagar": "tripura", "udaipur": "tripura",
}


def detect_state_from_coords(lat: float, lon: float, location_name: str = "") -> str:
    """
    Detect the North-Eastern state from GPS coordinates or location name.
    """
    loc_lower = (location_name or "").lower()
    for city_key, st in NER_CITY_STATE_MAP.items():
        if city_key in loc_lower:
            return st

    for state_key in STATE_LANGUAGE_MAP:
        if state_key in loc_lower:
            return state_key

    # Coordinate heuristic bounding for 8 NER states
    if 27.0 <= lat <= 28.2 and 88.0 <= lon <= 89.0:
        return "sikkim"
    if 26.5 <= lat <= 29.5 and 91.5 <= lon <= 97.5 and lat >= 26.8 and lon >= 92.5:
        return "arunachal"
    if 25.0 <= lat <= 26.2 and 89.8 <= lon <= 92.8:
        return "meghalaya"
    if 21.8 <= lat <= 24.5 and 92.2 <= lon <= 93.5:
        return "mizoram"
    if 22.8 <= lat <= 24.5 and 91.1 <= lon <= 92.6:
        return "tripura"
    if 23.8 <= lat <= 25.7 and 93.0 <= lon <= 94.8:
        return "manipur"
    if 25.1 <= lat <= 27.1 and 93.3 <= lon <= 95.3 and lon >= 93.8:
        return "nagaland"
    if 24.1 <= lat <= 28.0 and 89.7 <= lon <= 96.0:
        return "assam"

    return "assam"  # Default central NER state


def detect_state_and_language(
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    location_name: Optional[str] = ""
) -> Dict[str, Any]:
    """
    Detect state, primary language, native name, and secondary language.
    """
    safe_lat = lat if lat is not None else 26.2
    safe_lon = lon if lon is not None else 92.5
    state = detect_state_from_coords(safe_lat, safe_lon, location_name or "")
    info = STATE_LANGUAGE_MAP.get(state, STATE_LANGUAGE_MAP["assam"])
    return {
        "state": state.capitalize(),
        "primary_language": info["primary"],
        "native_name": info["native_name"],
        "secondary_language": info.get("secondary"),
    }


def get_regional_language(lat: float, lon: float, location_name: str = "") -> Tuple[str, str, str]:
    """
    Returns (state, primary_language, native_name) for a given location.
    """
    state = detect_state_from_coords(lat, lon, location_name)
    info = STATE_LANGUAGE_MAP.get(state, STATE_LANGUAGE_MAP["assam"])
    return state.capitalize(), info["primary"], info["native_name"]


def translate_with_groq(
    text: str,
    target_language: str,
    location_name: str = "Regional Sector",
    risk_level: str = "HIGH",
    groq_api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Translate an emergency alert into the native regional language using Groq API (Llama-3.3-70b / Llama-3.1-8b).
    Falls back gracefully to native regional templates if API key is not configured or offline.
    """
    key = groq_api_key or os.getenv("GROQ_API_KEY") or GROQ_API_KEY

    # 1. Attempt Groq API translation if key exists
    if key:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }
        prompt = (
            f"You are an official disaster management emergency translation assistant for North-East India.\n"
            f"Translate the following urgent landslide advisory into {target_language}.\n"
            f"Requirements:\n"
            f"- Make it clear, authoritative, and urgent for SMS broadcast to citizens.\n"
            f"- Include actionable safety guidance (avoid steep slopes, seek shelter).\n"
            f"- Keep it concise (under 240 characters for mobile SMS delivery).\n"
            f"- Output ONLY the final translated text with no greetings, preamble, quotes, or markdown.\n\n"
            f"Advisory to translate:\n\"{text}\""
        )

        candidate_models = ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "llama-3.1-8b-instant"]
        for model_id in candidate_models:
            payload = {
                "model": model_id,
                "messages": [
                    {"role": "system", "content": "You are a professional emergency broadcast translator."},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.2,
                "max_tokens": 256,
            }

            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=6)
                if resp.status_code == 200:
                    data = resp.json()
                    translated = data["choices"][0]["message"]["content"].strip().strip('"')
                    return {
                        "translated_text": translated,
                        "target_language": target_language,
                        "engine": f"Groq LPU ({model_id})",
                        "is_live_ai": True,
                    }
                else:
                    logger.warning(f"Groq API {model_id} returned {resp.status_code}: {resp.text[:120]}")
            except Exception as exc:
                logger.warning(f"Groq API {model_id} failed: {exc}")

    # 2. Authentic fallback using verified regional disaster templates
    template = OFFLINE_EMERGENCY_TEMPLATES.get(target_language)
    if not template:
        template = OFFLINE_EMERGENCY_TEMPLATES.get("Hindi", OFFLINE_EMERGENCY_TEMPLATES["English"])

    fallback_text = template.format(location=location_name, risk=risk_level)
    return {
        "translated_text": fallback_text,
        "target_language": target_language,
        "engine": "BhuRakshak Regional Verified Template (Add GROQ_API_KEY in .env for custom dynamic AI)",
        "is_live_ai": False,
    }
