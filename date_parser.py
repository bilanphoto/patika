"""
Date parser and intent analyzer for Thai shift queries.
"""

import re
from datetime import date, datetime, timedelta
from typing import Optional, Tuple, Dict, Any

THAI_MONTH_MAP = {
    "ม.ค.": 1, "มค": 1, "มกรา": 1, "มกราคม": 1, "มหราคม": 1, "มหรา": 1, "มคราคม": 1,
    "ก.พ.": 2, "กพ": 2, "กุมภา": 2, "กุมภาพันธ์": 2, "กุมพา": 2,
    "มี.ค.": 3, "มีค": 3, "มีนา": 3, "มีนาคม": 3,
    "เม.ย.": 4, "เมย": 4, "เมษา": 4, "เมษายน": 4,
    "พ.ค.": 5, "พค": 5, "พฤษภา": 5, "พฤษภาคม": 5,
    "มิ.ย.": 6, "มิย": 6, "มิถุนา": 6, "มิถุนายน": 6,
    "ก.ค.": 7, "กค": 7, "กรกฎา": 7, "กรกฎาคม": 7, "กค.": 7,
    "ส.ค.": 8, "สค": 8, "สิงหา": 8, "สิงหาคม": 8,
    "ก.ย.": 9, "กย": 9, "กันยา": 9, "กันยายน": 9,
    "ต.ค.": 10, "ตค": 10, "ตุลา": 10, "ตุลาคม": 10,
    "พ.ย.": 11, "พย": 11, "พฤศจิกา": 11, "พฤศจิกายน": 11,
    "ธ.ค.": 12, "ธค": 12, "ธันวา": 12, "ธันวาคม": 12,
}


def parse_thai_year(year_val: int) -> int:
    """Normalize 2-digit, BE (พ.ศ.), or CE (ค.ศ.) year to CE (ค.ศ.)"""
    # If 2-digit year (e.g. 70 -> 2570 BE -> 2027 CE, or 26 -> 2026)
    if year_val < 100:
        if year_val >= 50:  # e.g. 69, 70 => 2569, 2570 BE
            year_val += 2500
        else:
            year_val += 2000

    # If BE year (>= 2400)
    if year_val >= 2400:
        return year_val - 543
    return year_val


def extract_date(text: str, current_date: Optional[date] = None) -> Optional[date]:
    """Extract a target date from user text, defaulting to current_date."""
    if current_date is None:
        current_date = date.today()

    cleaned = text.strip().lower()

    # Relative days
    if "วันนี้" in cleaned or "today" in cleaned:
        return current_date
    if "พรุ่งนี้" in cleaned or "พรุ่ง" in cleaned or "tomorrow" in cleaned:
        return current_date + timedelta(days=1)
    if "มะรืน" in cleaned:
        return current_date + timedelta(days=2)
    if "เมื่อวาน" in cleaned or "วานนี้" in cleaned:
        return current_date - timedelta(days=1)

    # Pattern: DD/MM/YYYY or DD-MM-YYYY
    match_slash = re.search(r"(\d{1,2})[/\-\.](\d{1,2})[/\-\.](\d{2,4})", cleaned)
    if match_slash:
        day = int(match_slash.group(1))
        month = int(match_slash.group(2))
        raw_year = int(match_slash.group(3))
        year = parse_thai_year(raw_year)
        try:
            return date(year, month, day)
        except ValueError:
            pass

    # Pattern: "วันที่ 15 เดือนมีนาคม ปี 2570", "วันที่ 15 เดือนมีนา", "15 ม.ค. 70"
    month_pattern = "|".join([re.escape(k) for k in sorted(THAI_MONTH_MAP.keys(), key=len, reverse=True)])
    match_thai = re.search(
        rf"(?:วันที่\s*)?(\d{{1,2}})\s*(?:เดือน\s*)?({month_pattern})\s*(?:ปี\s*)?(?:[พค]\.?ศ\.?\s*)?(\d{{2,4}})?",
        cleaned
    )
    if match_thai:
        day = int(match_thai.group(1))
        month_str = match_thai.group(2)
        month = THAI_MONTH_MAP.get(month_str)
        raw_year = match_thai.group(3)
        if raw_year:
            year = parse_thai_year(int(raw_year))
        else:
            # If no year given, infer current year or next year if month already passed
            year = current_date.year
            if month < current_date.month or (month == current_date.month and day < current_date.day):
                year += 1
        try:
            return date(year, month, day)
        except ValueError:
            pass

    # Pattern: "วันที่ 15 เดือน 3 (ปี 70)"
    match_num_month = re.search(
        r"(?:วันที่\s*)?(\d{1,2})\s*เดือน\s*(\d{1,2})(?:\s*(?:ปี\s*)?(?:[พค]\.?ศ\.?\s*)?(\d{2,4}))?",
        cleaned
    )
    if match_num_month:
        day = int(match_num_month.group(1))
        month = int(match_num_month.group(2))
        raw_year = match_num_month.group(3)
        if 1 <= month <= 12:
            if raw_year:
                year = parse_thai_year(int(raw_year))
            else:
                year = current_date.year
                if month < current_date.month or (month == current_date.month and day < current_date.day):
                    year += 1
            try:
                return date(year, month, day)
            except ValueError:
                pass

    # Simple day only e.g. "วันที่ 15"
    match_day_only = re.search(r"วันที่\s*(\d{1,2})\b", cleaned)
    if match_day_only:
        day = int(match_day_only.group(1))
        try:
            return date(current_date.year, current_date.month, day)
        except ValueError:
            pass

    return None


def extract_month_and_year(text: str, current_date: Optional[date] = None) -> Tuple[int, int]:
    """Extract (year, month) from user query, defaulting to current month."""
    if current_date is None:
        current_date = date.today()

    cleaned = text.strip().lower()

    if "เดือนหน้า" in cleaned or "next month" in cleaned:
        if current_date.month == 12:
            return current_date.year + 1, 1
        return current_date.year, current_date.month + 1

    if "เดือนนี้" in cleaned or "this month" in cleaned:
        return current_date.year, current_date.month

    # Check for Thai month name
    month_pattern = "|".join([re.escape(k) for k in sorted(THAI_MONTH_MAP.keys(), key=len, reverse=True)])
    match = re.search(rf"(?:เดือน\s*)?({month_pattern})\s*(?:[พพ]\.?[ศศ]\.?\s*)?(\d{{2,4}})?", cleaned)
    if match:
        month_str = match.group(1)
        month = THAI_MONTH_MAP.get(month_str)
        raw_year = match.group(2)
        if raw_year:
            year = parse_thai_year(int(raw_year))
        else:
            year = current_date.year
        return year, month

    # Check for "เดือน 11" or "เดือน 1/70"
    match_num = re.search(r"เดือน\s*(\d{1,2})(?:[/\-](\d{2,4}))?", cleaned)
    if match_num:
        month = int(match_num.group(1))
        if 1 <= month <= 12:
            raw_year = match_num.group(2)
            year = parse_thai_year(int(raw_year)) if raw_year else current_date.year
            return year, month

    return current_date.year, current_date.month


def parse_user_intent(text: str, current_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Parse user message into intent and extracted entities.
    Intents:
    - CHECK_SHIFT: Asking about a shift on a specific date
    - CHECK_MONTH: Asking about a full month schedule
    - FIND_OT: Finding OT or candidate teams for a date
    - CHECK_TEAM: Asking about a specific team's schedule
    - HELP: Asking for help or menu
    """
    if current_date is None:
        current_date = date.today()

    cleaned = text.strip()
    upper = cleaned.upper()

    # Detect team mention (A, B, C, D or Thai spoken เอ, บี, ซี, ดี)
    team = None
    thai_team_map = {"เอ": "A", "บี": "B", "ซี": "C", "ดี": "D"}
    team_match = re.search(r"(?:ทีม|กะ|team)\s*([ABCD])\b", upper)
    if team_match:
        team = team_match.group(1)
    else:
        thai_team_match = re.search(r"(?:ทีม|กะ)\s*(เอ|บี|ซี|ดี)", cleaned)
        if thai_team_match:
            team = thai_team_map[thai_team_match.group(1)]
        else:
            # Also match standalone 'กะ a', 'กะa'
            team_match = re.search(r"\b([ABCD])\b", upper)
            if team_match and ("กะ" in cleaned or "ทีม" in cleaned):
                team = team_match.group(1)

    # Detect OT keyword
    is_ot = any(k in cleaned.lower() for k in ["ot", "โอที", "หาคน", "แทนกะ", "คนแทน", "ว่าง"])

    # Detect monthly query keywords
    is_month = any(k in cleaned for k in ["แบบเดือน", "รายเดือน", "ทั้งเดือน", "ตารางเดือน", "ปฏิทินเดือน", "เดือนนี้", "เดือนหน้า"]) or (
        "เดือน" in cleaned and not extract_date(cleaned, current_date)
    )

    # Detect shift type (เช้า/ดึก)
    shift_type = None
    if "เช้า" in cleaned or "day" in cleaned.lower():
        shift_type = "day"
    elif "ดึก" in cleaned or "night" in cleaned.lower():
        shift_type = "night"

    if any(k in cleaned.lower() for k in ["วิธีใช้", "เมนู", "คำสั่ง", "help", "ช่วย"]):
        return {"intent": "HELP"}

    if is_ot:
        extracted_date = extract_date(cleaned, current_date)
        return {
            "intent": "FIND_OT",
            "target_date": extracted_date or current_date,
            "shift_type": shift_type,
            "team": team
        }

    if is_month:
        year, month = extract_month_and_year(cleaned, current_date)
        return {
            "intent": "CHECK_MONTH",
            "year": year,
            "month": month,
            "team": team
        }

    # Extract single date
    extracted_date = extract_date(cleaned, current_date)

    if team and not extracted_date and any(k in cleaned for k in ["ตาราง", "สัปดาห์", "ของฉัน"]):
        return {
            "intent": "CHECK_TEAM",
            "team": team,
            "target_date": current_date
        }

    # If date was explicitly found, or shift-related words appear
    has_shift_keyword = any(k in cleaned.lower() for k in ["กะ", "เวร", "shift", "ทำงาน", "เข้าเวร"])
    if extracted_date or has_shift_keyword:
        target = extracted_date or current_date
        return {
            "intent": "CHECK_SHIFT",
            "target_date": target,
            "team": team
        }

    # General chat or unrelated text
    return {"intent": "OTHER"}
