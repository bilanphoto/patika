"""
Gemini AI Voice & Natural Language Assistant for Shift Calendar.
Uses Google GenAI (gemini-3.5-flash-lite) to natively listen to Thai audio
and extract structured intent/date/team, then computes exact shifts via shift_engine.py.
"""

import json
import os
from datetime import date
from typing import Dict, Any, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types

from shift_engine import get_shift_for_date, get_ot_candidates, get_month_schedule, format_thai_date
from date_parser import parse_user_intent

load_dotenv()

GEMINI_MODEL = "gemini-3.5-flash-lite"


def _get_client() -> Optional[genai.Client]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        return None
    return genai.Client(api_key=api_key)


def _build_system_prompt(today: date) -> str:
    be_year = today.year + 543
    return f"""คุณคือผู้ช่วยวิเคราะห์คำสั่งเสียงภาษาไทยสำหรับระบบปฏิทินกะงาน (Shift Calendar)
วันนี้คือ: {today.isoformat()} ({format_thai_date(today)}, พ.ศ. {be_year})

ระบบมี 4 ทีม: A, B, C, D (ภาษาพูดไทย: เอ=A, บี=B, ซี=C, ดี=D)
หน้าที่ของคุณคือถอดเสียงภาษาไทย (ถ้าเป็นไฟล์เสียง) และแปลงคำถามของผู้ใช้เป็น JSON เท่านั้น ตามโครงสร้างนี้:
{{
  "transcript": "ข้อความภาษาไทยที่ผู้ใช้พูดหรือพิมพ์",
  "intent": "CHECK_SHIFT" | "FIND_OT" | "CHECK_MONTH" | "CHECK_TEAM" | "OTHER",
  "year": <ปี ค.ศ. เป็นตัวเลข 4 หลัก เช่น 2027 หรือ null>,
  "month": <เดือน 1-12 หรือ null>,
  "day": <วันที่ 1-31 หรือ null>,
  "team": "A" | "B" | "C" | "D" | null,
  "shift_type": "day" | "night" | null
}}

กฎการตีความวันที่และเจตนา:
1. ถ้าผู้ใช้พูดปี พ.ศ. เช่น "70", "2570" ให้แปลงเป็น ค.ศ. (2570 - 543 = 2027)
2. ถ้าไม่ระบุปี ให้เลือกปีที่สมเหตุสมผลจากวันนี้ ({today.isoformat()}): เช่น ถ้าวันนี้เดือน 12 ปี 2026 แล้วถาม "วันที่ 15 เดือนมีนา" ให้เป็น 2027-03-15
3. คำนวณวันสัมพัทธ์ได้ เช่น "พรุ่งนี้", "มะรืน", "อีก 3 วัน", "วันศุกร์หน้า", "ต้นเดือนหน้า"
4. ถ้าถามหาคนทำโอที/คนว่าง/คนแทนกะ ให้ตั้ง intent = "FIND_OT"
5. ถ้าขอดูตารางทั้งเดือน (ไม่มีวันที่เจาะจง) ให้ตั้ง intent = "CHECK_MONTH" และ day = null
6. ถ้าถามเจาะจงวัน เช่น "วันที่ 15 เดือนมีนากะอะไร", "พรุ่งนี้ทีมเอเข้ากะไหน" ให้ตั้ง intent = "CHECK_SHIFT"
7. ตอบกลับเป็น JSON ที่ถูกต้องเท่านั้น ห้ามมีคำอธิบายอื่น
"""


def _build_response_from_parsed(
    transcript: str,
    intent: str,
    target_year: Optional[int],
    target_month: Optional[int],
    target_day: Optional[int],
    team: Optional[str],
    shift_type: Optional[str],
    today: date,
    powered_by: str = "gemini"
) -> Dict[str, Any]:
    """Run exact shift_engine math from structured fields and build UI/voice response."""
    clean_team = team.upper().strip() if isinstance(team, str) and team.upper().strip() in ["A", "B", "C", "D"] else None

    if intent in ["CHECK_SHIFT", "FIND_OT"]:
        try:
            y = int(target_year) if target_year else today.year
            m = int(target_month) if target_month else today.month
            d = int(target_day) if target_day else today.day
            target = date(y, m, d)
        except Exception:
            target = today

        if intent == "CHECK_SHIFT":
            shift = get_shift_for_date(target)
            day_code = shift["day_shift"]["code"]
            night_code = shift["night_shift"]["code"]
            off_list = " และ ".join(f"ทีม {t}" for t in shift["off_teams"])

            if clean_team:
                status = shift["team_status"].get(clean_team, "")
                spoken = f"{shift['thai_date']} ทีม {clean_team} เข้าเวร {status} ครับ"
                display = f"{shift['thai_date']} — ทีม {clean_team}: {status} (เช้า: {day_code} | ดึก: {night_code})"
            else:
                spoken = (
                    f"{shift['thai_date']} กะเช้าคือ {day_code} "
                    f"กะดึกคือ {night_code} "
                    f"และทีมที่หยุดคือ {off_list} ครับ"
                )
                display = f"{shift['thai_date']} — ☀️ เช้า: {day_code} | 🌙 ดึก: {night_code} | 🏖️ หยุด: {off_list}"

            return {
                "transcript": transcript,
                "intent": intent,
                "powered_by": powered_by,
                "spoken_reply": spoken,
                "display_reply": display,
                "navigate": {
                    "year": target.year,
                    "month": target.month,
                    "day": target.day,
                    "team": clean_team,
                    "view": "cards"
                },
                "data": shift
            }

        else:  # FIND_OT
            ot = get_ot_candidates(target, shift_type)
            avail_str = " และ ".join(f"ทีม {t}" for t in ot["available_teams"])
            spoken = f"{ot['thai_date']} ทีมที่หยุดและว่างทำโอทีคือ {avail_str} ครับ"
            display = f"📢 หาคนทำ OT {ot['thai_date']} — 🎯 ว่างทำ OT: {avail_str}"
            return {
                "transcript": transcript,
                "intent": intent,
                "powered_by": powered_by,
                "spoken_reply": spoken,
                "display_reply": display,
                "navigate": {
                    "year": target.year,
                    "month": target.month,
                    "day": target.day,
                    "team": None,
                    "view": "cards"
                },
                "data": ot
            }

    elif intent == "CHECK_MONTH":
        y = int(target_year) if target_year else today.year
        m = int(target_month) if target_month else today.month
        if not (1 <= m <= 12):
            m = today.month
        m_data = get_month_schedule(y, m, clean_team)
        if clean_team and m_data.get("team_stats"):
            st = m_data["team_stats"]
            spoken = f"ตาราง{m_data['thai_title']} ทีม {clean_team} เข้ากะเช้า {st['Day']} วัน กะดึก {st['Night']} วัน และวันหยุด {st['OFF']} วันครับ"
            display = f"🗓️ {m_data['thai_title']} (ทีม {clean_team}) — ☀️ เช้า {st['Day']} วัน | 🌙 ดึก {st['Night']} วัน | 🏖️ หยุด {st['OFF']} วัน"
        else:
            spoken = f"เปิดตารางกะรวม {m_data['thai_title']} ให้แล้วครับ"
            display = f"🗓️ ตารางกะรวม {m_data['thai_title']}"
        return {
            "transcript": transcript,
            "intent": intent,
            "powered_by": powered_by,
            "spoken_reply": spoken,
            "display_reply": display,
            "navigate": {
                "year": y,
                "month": m,
                "day": None,
                "team": clean_team,
                "view": "calendar"
            },
            "data": m_data
        }

    elif intent == "CHECK_TEAM" and clean_team:
        shift = get_shift_for_date(today)
        status = shift["team_status"].get(clean_team, "")
        spoken = f"วันนี้ทีม {clean_team} เป็น {status} ครับ เปิดตารางของทีม {clean_team} ให้แล้ว"
        display = f"ทีม {clean_team} วันนี้ ({shift['thai_date']}): {status}"
        return {
            "transcript": transcript,
            "intent": intent,
            "powered_by": powered_by,
            "spoken_reply": spoken,
            "display_reply": display,
            "navigate": {
                "year": today.year,
                "month": today.month,
                "day": today.day,
                "team": clean_team,
                "view": "cards"
            },
            "data": shift
        }

    spoken = "ขออภัยครับ ผมยังไม่เข้าใจคำถาม ลองพูดเช่น วันที่ 15 เดือนมีนากะอะไร หรือ หาคนทำโอทีพรุ่งนี้ ครับ"
    return {
        "transcript": transcript,
        "intent": "OTHER",
        "powered_by": powered_by,
        "spoken_reply": spoken,
        "display_reply": f"💡 ได้ยินว่า: \"{transcript}\" — ลองถามเช่น \"วันที่ 15 เดือนมีนากะอะไร\" หรือ \"อีก 3 วันทีมเอกะอะไร\"",
        "navigate": None,
        "data": None
    }


def _fallback_text_query(text: str, today: date) -> Dict[str, Any]:
    """Local deterministic fallback using date_parser.py."""
    parsed = parse_user_intent(text, current_date=today)
    intent = parsed["intent"]
    if intent in ["CHECK_SHIFT", "FIND_OT"]:
        td = parsed["target_date"]
        return _build_response_from_parsed(
            transcript=text,
            intent=intent,
            target_year=td.year,
            target_month=td.month,
            target_day=td.day,
            team=parsed.get("team"),
            shift_type=parsed.get("shift_type"),
            today=today,
            powered_by="local"
        )
    elif intent == "CHECK_MONTH":
        return _build_response_from_parsed(
            transcript=text,
            intent=intent,
            target_year=parsed["year"],
            target_month=parsed["month"],
            target_day=None,
            team=parsed.get("team"),
            shift_type=None,
            today=today,
            powered_by="local"
        )
    elif intent == "CHECK_TEAM":
        return _build_response_from_parsed(
            transcript=text,
            intent=intent,
            target_year=today.year,
            target_month=today.month,
            target_day=today.day,
            team=parsed.get("team"),
            shift_type=None,
            today=today,
            powered_by="local"
        )
    return _build_response_from_parsed(
        transcript=text,
        intent="OTHER",
        target_year=None,
        target_month=None,
        target_day=None,
        team=None,
        shift_type=None,
        today=today,
        powered_by="local"
    )


def _extract_json_dict(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        cleaned = "\n".join(line for line in lines if not line.strip().startswith("```"))
    return json.loads(cleaned.strip())


def process_audio_query(audio_bytes: bytes, mime_type: str, today: Optional[date] = None) -> Dict[str, Any]:
    """Send raw audio directly to Gemini AI for Thai speech understanding + intent extraction."""
    if today is None:
        today = date.today()

    client = _get_client()
    if not client:
        return {
            "transcript": "",
            "intent": "ERROR",
            "powered_by": "none",
            "spoken_reply": "ยังไม่ได้ตั้งค่า GEMINI_API_KEY ในระบบครับ",
            "display_reply": "❌ ยังไม่ได้ตั้งค่า GEMINI_API_KEY ในไฟล์ .env",
            "navigate": None,
            "data": None
        }

    # Normalize mime_type (strip codec suffix like 'audio/webm;codecs=opus')
    clean_mime = (mime_type or "audio/webm").split(";")[0].strip()

    try:
        prompt = _build_system_prompt(today)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type=clean_mime),
                prompt
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.0
            )
        )
        parsed = _extract_json_dict(response.text)
        return _build_response_from_parsed(
            transcript=parsed.get("transcript", ""),
            intent=parsed.get("intent", "OTHER"),
            target_year=parsed.get("year"),
            target_month=parsed.get("month"),
            target_day=parsed.get("day"),
            team=parsed.get("team"),
            shift_type=parsed.get("shift_type"),
            today=today,
            powered_by="gemini"
        )
    except Exception as e:
        return {
            "transcript": "",
            "intent": "ERROR",
            "powered_by": "gemini",
            "spoken_reply": "เกิดข้อผิดพลาดในการวิเคราะห์เสียง กรุณาลองพูดใหม่อีกครั้งครับ",
            "display_reply": f"❌ AI วิเคราะห์เสียงไม่สำเร็จ: {str(e)[:120]}",
            "navigate": None,
            "data": None
        }


def process_text_query(text: str, today: Optional[date] = None) -> Dict[str, Any]:
    """Process natural-language Thai text using Gemini AI, with fast local fallback."""
    if today is None:
        today = date.today()

    client = _get_client()
    if not client:
        return _fallback_text_query(text, today)

    try:
        prompt = _build_system_prompt(today) + f"\n\nข้อความผู้ใช้: \"{text}\""
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.0
            )
        )
        parsed = _extract_json_dict(response.text)
        return _build_response_from_parsed(
            transcript=parsed.get("transcript") or text,
            intent=parsed.get("intent", "OTHER"),
            target_year=parsed.get("year"),
            target_month=parsed.get("month"),
            target_day=parsed.get("day"),
            team=parsed.get("team"),
            shift_type=parsed.get("shift_type"),
            today=today,
            powered_by="gemini"
        )
    except Exception:
        return _fallback_text_query(text, today)
