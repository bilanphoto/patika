"""
Shift Engine for 4-Team 2-Shift 8-Day Rotation Cycle.
Cycle starts at base date: 2026-11-01 (1 พฤศจิกายน 2569 / 2026)

Cycle Details (8-Day pattern):
Each team follows: 2 Days -> 3 Off -> 2 Nights -> 1 Off (Total 8 days)
In any given day:
- 1 Team works Day Shift
- 1 Team works Night Shift
- 2 Teams are OFF (available for OT)
"""

import calendar
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any

# Anchor date: November 1, 2026
BASE_DATE = date(2026, 11, 1)

DAY_SHIFT_TIME = "08:00 - 20:00 น."
NIGHT_SHIFT_TIME = "20:00 - 08:00 น."

# Shift metadata in 8-day cycle:
# index 0: 2026-11-01 (B Day 2, D Night 1)
# index 1: 2026-11-02 (A Day 1, D Night 2)
# index 2: 2026-11-03 (A Day 2, C Night 1)
# index 3: 2026-11-04 (D Day 1, C Night 2)
# index 4: 2026-11-05 (D Day 2, B Night 1)
# index 5: 2026-11-06 (C Day 1, B Night 2)
# index 6: 2026-11-07 (C Day 2, A Night 1)
# index 7: 2026-11-08 (B Day 1, A Night 2)
CYCLE_DAYS = [
    {
        "day_index": 0,
        "day_shift": {"team": "B", "code": "B Day 2", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "D", "code": "D Night 1", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["A", "C"],
        "team_status": {"A": "OFF (วันหยุด)", "B": "Day 2 (กะเช้า)", "C": "OFF (วันหยุด)", "D": "Night 1 (กะดึก)"}
    },
    {
        "day_index": 1,
        "day_shift": {"team": "A", "code": "A Day 1", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "D", "code": "D Night 2", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["B", "C"],
        "team_status": {"A": "Day 1 (กะเช้า)", "B": "OFF (วันหยุด)", "C": "OFF (วันหยุด)", "D": "Night 2 (กะดึก)"}
    },
    {
        "day_index": 2,
        "day_shift": {"team": "A", "code": "A Day 2", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "C", "code": "C Night 1", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["B", "D"],
        "team_status": {"A": "Day 2 (กะเช้า)", "B": "OFF (วันหยุด)", "C": "Night 1 (กะดึก)", "D": "OFF (วันหยุด)"}
    },
    {
        "day_index": 3,
        "day_shift": {"team": "D", "code": "D Day 1", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "C", "code": "C Night 2", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["A", "B"],
        "team_status": {"A": "OFF (วันหยุด)", "B": "OFF (วันหยุด)", "C": "Night 2 (กะดึก)", "D": "Day 1 (กะเช้า)"}
    },
    {
        "day_index": 4,
        "day_shift": {"team": "D", "code": "D Day 2", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "B", "code": "B Night 1", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["A", "C"],
        "team_status": {"A": "OFF (วันหยุด)", "B": "Night 1 (กะดึก)", "C": "OFF (วันหยุด)", "D": "Day 2 (กะเช้า)"}
    },
    {
        "day_index": 5,
        "day_shift": {"team": "C", "code": "C Day 1", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "B", "code": "B Night 2", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["A", "D"],
        "team_status": {"A": "OFF (วันหยุด)", "B": "Night 2 (กะดึก)", "C": "Day 1 (กะเช้า)", "D": "OFF (วันหยุด)"}
    },
    {
        "day_index": 6,
        "day_shift": {"team": "C", "code": "C Day 2", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "A", "code": "A Night 1", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["B", "D"],
        "team_status": {"A": "Night 1 (กะดึก)", "B": "OFF (วันหยุด)", "C": "Day 2 (กะเช้า)", "D": "OFF (วันหยุด)"}
    },
    {
        "day_index": 7,
        "day_shift": {"team": "B", "code": "B Day 1", "time": DAY_SHIFT_TIME},
        "night_shift": {"team": "A", "code": "A Night 2", "time": NIGHT_SHIFT_TIME},
        "off_teams": ["C", "D"],
        "team_status": {"A": "Night 2 (กะดึก)", "B": "Day 1 (กะเช้า)", "C": "OFF (วันหยุด)", "D": "OFF (วันหยุด)"}
    }
]

THAI_MONTHS = [
    "", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
    "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"
]

THAI_DAYS = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]


THAI_DAYS_SUNDAY_FIRST = [
    {"name": "อาทิตย์", "short": "อา", "color": "#DC2626"},
    {"name": "จันทร์", "short": "จ", "color": "#EAB308"},
    {"name": "อังคาร", "short": "อ", "color": "#EC4899"},
    {"name": "พุธ", "short": "พ", "color": "#10B981"},
    {"name": "พฤหัสบดี", "short": "พฤ", "color": "#F97316"},
    {"name": "ศุกร์", "short": "ศ", "color": "#06B6D4"},
    {"name": "เสาร์", "short": "เส", "color": "#8B5CF6"},
]


def format_thai_date(d: date) -> str:
    """Format date to readable Thai format, e.g. 'วันศุกร์ที่ 15 มกราคม 2570'"""
    day_name = THAI_DAYS[d.weekday()]
    month_name = THAI_MONTHS[d.month]
    be_year = d.year + 543
    return f"วัน{day_name}ที่ {d.day} {month_name} {be_year}"


def get_shift_for_date(target_date: date) -> Dict[str, Any]:
    """Calculate shift details for a given date."""
    diff_days = (target_date - BASE_DATE).days
    cycle_idx = diff_days % 8
    info = CYCLE_DAYS[cycle_idx]
    
    return {
        "date": target_date.isoformat(),
        "thai_date": format_thai_date(target_date),
        "day_index": cycle_idx,
        "day_shift": info["day_shift"],
        "night_shift": info["night_shift"],
        "off_teams": info["off_teams"],
        "team_status": info["team_status"]
    }


def get_ot_candidates(target_date: date, shift_type: Optional[str] = None) -> Dict[str, Any]:
    """
    Get eligible teams/candidates available for overtime on target date.
    shift_type can be 'day', 'night', or None (both).
    """
    shift_info = get_shift_for_date(target_date)
    off_teams = shift_info["off_teams"]
    
    return {
        "date": target_date.isoformat(),
        "thai_date": format_thai_date(target_date),
        "shift_type": shift_type or "any",
        "day_shift": shift_info["day_shift"],
        "night_shift": shift_info["night_shift"],
        "available_teams": off_teams,
        "recommendation": f"ทีม {', '.join(off_teams)} เป็นวันหยุด (Day Off) สามารถเข้าทำ OT ได้"
    }


def get_team_schedule(team_name: str, start_date: date, days: int = 7) -> List[Dict[str, Any]]:
    """Get schedule for a specific team (A, B, C, or D) for a number of days."""
    team = team_name.upper().strip()
    results = []
    for i in range(days):
        current_date = start_date + timedelta(days=i)
        shift = get_shift_for_date(current_date)
        status = shift["team_status"].get(team, "Unknown")
        results.append({
            "date": current_date.isoformat(),
            "thai_date": format_thai_date(current_date),
            "status": status,
            "is_off": "OFF" in status,
            "is_day": "Day" in status,
            "is_night": "Night" in status
        })
    return results


def get_month_schedule(year: int, month: int, team: Optional[str] = None) -> Dict[str, Any]:
    """Get full month schedule grouped by weeks and a standard 7-day Sunday-Saturday grid."""
    _, num_days = calendar.monthrange(year, month)
    days_list = []
    weeks = []
    current_week = []

    stats = {"Day": 0, "Night": 0, "OFF": 0}
    team_upper = team.upper().strip() if team else None

    # Standard Sunday-first calendar grid (matches Google Calendar layout)
    cal = calendar.Calendar(firstweekday=calendar.SUNDAY)
    grid_matrix = cal.monthdatescalendar(year, month)
    grid_weeks = []

    for row in grid_matrix:
        grid_row = []
        for cur_date in row:
            shift = get_shift_for_date(cur_date)
            in_month = (cur_date.month == month)
            team_stat = None

            if team_upper:
                status = shift["team_status"].get(team_upper, "")
                if in_month:
                    if "Day" in status:
                        stats["Day"] += 1
                    elif "Night" in status:
                        stats["Night"] += 1
                    elif "OFF" in status:
                        stats["OFF"] += 1
                team_stat = status

            # Short label e.g. "1 พ.ย." or "1 ธ.ค." on the 1st of any month
            display_day = str(cur_date.day)
            if cur_date.day == 1:
                display_day = f"1 {THAI_MONTHS[cur_date.month][:4]}"

            grid_day = {
                "day": cur_date.day,
                "display_day": display_day,
                "date": cur_date.isoformat(),
                "thai_date": format_thai_date(cur_date),
                "in_month": in_month,
                "weekday": cur_date.weekday(),
                "weekday_name": THAI_DAYS[cur_date.weekday()],
                "day_shift": shift["day_shift"]["code"],
                "night_shift": shift["night_shift"]["code"],
                "off_teams": shift["off_teams"],
                "team_status": team_stat
            }
            grid_row.append(grid_day)

            # Collect for in-month list
            if in_month:
                days_list.append(grid_day)

        grid_weeks.append(grid_row)

    # In-month week chunks for LINE flex carousel
    for d_item in days_list:
        current_week.append(d_item)
        if d_item["weekday"] == 6 or d_item["day"] == num_days:
            weeks.append(current_week)
            current_week = []

    be_year = year + 543
    month_name = THAI_MONTHS[month]

    return {
        "year": year,
        "be_year": be_year,
        "month": month,
        "month_name": month_name,
        "thai_title": f"เดือน{month_name} {be_year}",
        "num_days": num_days,
        "team": team_upper,
        "team_stats": stats if team_upper else None,
        "days": days_list,
        "weeks": weeks,
        "grid_weeks": grid_weeks
    }

