"""
Support Shift (เสริมกะ) Engine and Persistence.
Handles members (OAT, TOM, LIK) and assignments for Team A supporting:
- Team D Day Shift (เสริมกะ D เช้า)
- Team B Night Shift (เสริมกะ B ดึก)
"""

import os
import json
from datetime import date, timedelta
from typing import Dict, List, Optional, Any
import calendar

from shift_engine import get_shift_for_date, THAI_MONTHS, THAI_DAYS

DATA_FILE = os.path.join(os.path.dirname(__file__), "support_shifts_data.json")

DEFAULT_MEMBERS = ["OAT", "TOM", "LIK"]
DEFAULT_ROTATION_ORDER = ["TOM", "LIK", "OAT"]


def load_data() -> Dict[str, Any]:
    """Load members, rotation order, and manual overrides from JSON file."""
    if not os.path.exists(DATA_FILE):
        data = {
            "members": DEFAULT_MEMBERS,
            "rotation_order": DEFAULT_ROTATION_ORDER,
            "overrides": {}
        }
        save_data(data)
        return data

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "rotation_order" not in data:
                data["rotation_order"] = DEFAULT_ROTATION_ORDER
            if "members" not in data:
                data["members"] = DEFAULT_MEMBERS
            return data
    except Exception:
        return {
            "members": DEFAULT_MEMBERS,
            "rotation_order": DEFAULT_ROTATION_ORDER,
            "overrides": {}
        }


def save_data(data: Dict[str, Any]):
    """Save data to JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_members() -> List[str]:
    """Get list of current members."""
    data = load_data()
    return data.get("members", DEFAULT_MEMBERS)


def get_rotation_order() -> List[str]:
    """Get active rotation order."""
    data = load_data()
    return data.get("rotation_order", DEFAULT_ROTATION_ORDER)


def replace_member(old_name: str, new_name: str):
    """
    Replace old_name with new_name everywhere:
    - In members list
    - In rotation_order (maintains the exact same shift schedule)
    - In all historical/future manual overrides
    """
    old_val = old_name.strip().upper()
    new_val = new_name.strip().upper()
    if not old_val or not new_val or old_val == new_val:
        return

    data = load_data()
    members = data.get("members", DEFAULT_MEMBERS)
    rotation = data.get("rotation_order", DEFAULT_ROTATION_ORDER)
    overrides = data.get("overrides", {})

    # Replace in members
    data["members"] = [new_val if m == old_val else m for m in members]
    if new_val not in data["members"]:
        data["members"].append(new_val)

    # Replace in rotation order
    data["rotation_order"] = [new_val if r == old_val else r for r in rotation]

    # Replace in overrides
    for d_key, slots in overrides.items():
        if slots.get("support_d_day") == old_val:
            slots["support_d_day"] = new_val
        if slots.get("support_b_night") == old_val:
            slots["support_b_night"] = new_val

    save_data(data)


def swap_members(name_a: str, name_b: str):
    """
    Swap all shift assignments between Person A and Person B everywhere:
    - Swaps their positions in rotation_order
    - Swaps their manual overrides across all dates
    """
    val_a = name_a.strip().upper()
    val_b = name_b.strip().upper()
    if not val_a or not val_b or val_a == val_b:
        return

    data = load_data()
    rotation = data.get("rotation_order", DEFAULT_ROTATION_ORDER)
    overrides = data.get("overrides", {})

    # Swap in rotation_order
    new_rotation = []
    for r in rotation:
        if r == val_a:
            new_rotation.append(val_b)
        elif r == val_b:
            new_rotation.append(val_a)
        else:
            new_rotation.append(r)
    data["rotation_order"] = new_rotation

    # Swap in overrides
    for d_key, slots in overrides.items():
        sd = slots.get("support_d_day")
        if sd == val_a:
            slots["support_d_day"] = val_b
        elif sd == val_b:
            slots["support_d_day"] = val_a

        sb = slots.get("support_b_night")
        if sb == val_a:
            slots["support_b_night"] = val_b
        elif sb == val_b:
            slots["support_b_night"] = val_a

    save_data(data)


def remove_member(name: str, replacement: Optional[str] = None):
    """
    Remove a member. If replacement is given, replaces with that person.
    Otherwise removes from lists.
    """
    target = name.strip().upper()
    if replacement:
        replace_member(target, replacement)
        # remove target if still in members
        data = load_data()
        data["members"] = [m for m in data["members"] if m != target]
        save_data(data)
        return

    data = load_data()
    data["members"] = [m for m in data.get("members", []) if m != target]
    data["rotation_order"] = [r for r in data.get("rotation_order", []) if r != target]
    # In overrides, set to None
    for d_key, slots in data.get("overrides", {}).items():
        if slots.get("support_d_day") == target:
            slots["support_d_day"] = None
        if slots.get("support_b_night") == target:
            slots["support_b_night"] = None
    save_data(data)


def update_members(new_members: List[str]):
    """Update member list."""
    data = load_data()
    data["members"] = [m.strip().upper() for m in new_members if m.strip()]
    # Ensure rotation_order contains valid members
    rot = data.get("rotation_order", DEFAULT_ROTATION_ORDER)
    valid_rot = [r for r in rot if r in data["members"]]
    for m in data["members"]:
        if m not in valid_rot:
            valid_rot.append(m)
    data["rotation_order"] = valid_rot
    save_data(data)


def set_assignment(date_str: str, slot: str, member: Optional[str]):
    """
    Set manual assignment override.
    slot: 'support_d_day' or 'support_b_night'
    member: member name or empty/None to clear
    """
    data = load_data()
    if date_str not in data["overrides"]:
        data["overrides"][date_str] = {}

    member_val = member.strip().upper() if member and member.strip() else None
    data["overrides"][date_str][slot] = member_val
    save_data(data)


def compute_default_support_rotation(target_date: date) -> Dict[str, Optional[str]]:
    """
    Compute mathematically which staff member from Team A is assigned to support:
    - Team D Day Shift (on D Day 1 and D Day 2)
    - Team B Night Shift (on B Night 1 and B Night 2)
    Returns: {"support_d_day": Optional[str], "support_b_night": Optional[str]}
    """
    shift = get_shift_for_date(target_date)
    day_idx = shift["day_index"]

    # In 8-day cycle:
    # Day 0: B Day 2, D Night 1 (A is OFF)
    # Day 1: A Day 1 (OM01)
    # Day 2: A Day 2 (OM01)
    # Day 3: D Day 1, C Night 2 (A is OFF -> D Day 1 needs support)
    # Day 4: D Day 2, B Night 1 (A is OFF -> D Day 2 & B Night 1 need support)
    # Day 5: C Day 1, B Night 2 (A is OFF -> B Night 2 needs support)
    # Day 6: A Night 1 (ON01)
    # Day 7: A Night 2 (ON01)

    # Let's count how many 8-day cycles have passed since 2026-11-01 (cycle 0)
    base_date = date(2026, 11, 1)
    days_diff = (target_date - base_date).days
    cycle_num = days_diff // 8

    # Get dynamic rotation order
    rot = get_rotation_order()
    n = len(rot)
    if n == 0:
        return {"support_d_day": None, "support_b_night": None}

    d_day_member = rot[cycle_num % n]
    b_night_member = rot[(cycle_num + 1) % n] if n > 1 else rot[0]

    support_d = None
    support_b = None

    if day_idx in [3, 4]:
        support_d = d_day_member
    if day_idx in [4, 5]:
        support_b = b_night_member

    return {
        "support_d_day": support_d,
        "support_b_night": support_b
    }


def get_support_month_schedule(year: int, month: int, team: str = "A") -> Dict[str, Any]:
    """
    Generate full support calendar for the month matching user's image:
    - Shows OM01 (Day), ON01 (Night), or 'หยุด'
    - Shows support_d_day (Blue) and support_b_night (Green) on eligible off days
    - Merges default rotation with user dropdown overrides
    """
    data = load_data()
    members = data.get("members", DEFAULT_MEMBERS)
    overrides = data.get("overrides", {})

    cal = calendar.Calendar(firstweekday=calendar.SUNDAY)
    grid_matrix = cal.monthdatescalendar(year, month)
    grid_weeks = []

    # Member work counts
    stats = {m: {"d_day": 0, "b_night": 0, "total": 0} for m in members}

    for row in grid_matrix:
        grid_row = []
        for cur_date in row:
            iso_d = cur_date.isoformat()
            shift = get_shift_for_date(cur_date)
            in_month = (cur_date.month == month)

            # Team A main shift
            status_a = shift["team_status"].get(team.upper(), "")
            if "Day 1" in status_a or "Day 2" in status_a:
                main_code = "OM01"
                main_label = "08:00 - 20:00"
                is_off = False
            elif "Night 1" in status_a or "Night 2" in status_a:
                main_code = "ON01"
                main_label = "20:00 - 08:00"
                is_off = False
            else:
                main_code = "หยุด"
                main_label = ""
                is_off = True

            # Support shifts defaults
            defaults = compute_default_support_rotation(cur_date)
            d_day = defaults["support_d_day"]
            b_night = defaults["support_b_night"]

            # Check user overrides
            if iso_d in overrides:
                if "support_d_day" in overrides[iso_d]:
                    d_day = overrides[iso_d]["support_d_day"]
                if "support_b_night" in overrides[iso_d]:
                    b_night = overrides[iso_d]["support_b_night"]

            # Accumulate stats if in month
            if in_month:
                if d_day and d_day in stats:
                    stats[d_day]["d_day"] += 1
                    stats[d_day]["total"] += 1
                if b_night and b_night in stats:
                    stats[b_night]["b_night"] += 1
                    stats[b_night]["total"] += 1

            day_obj = {
                "day": cur_date.day,
                "display_day": f"{cur_date.day} {THAI_MONTHS[cur_date.month][:4]}" if cur_date.day == 1 else str(cur_date.day),
                "date": iso_d,
                "thai_date": shift["thai_date"],
                "in_month": in_month,
                "weekday": cur_date.weekday(),
                "main_code": main_code,
                "main_label": main_label,
                "is_off": is_off,
                # Eligible support slots (only on days Team D is on day, or Team B is on night)
                "has_support_d_slot": shift["day_index"] in [3, 4],
                "has_support_b_slot": shift["day_index"] in [4, 5],
                "support_d_day": d_day,
                "support_b_night": b_night,
                "is_today": (iso_d == date.today().isoformat())
            }
            grid_row.append(day_obj)

        grid_weeks.append(grid_row)

    be_year = year + 543
    month_name = THAI_MONTHS[month]

    return {
        "year": year,
        "be_year": be_year,
        "month": month,
        "month_name": month_name,
        "thai_title": f"ตารางเสริมกะ {team} เดือน{month_name} {be_year}",
        "team": team,
        "members": members,
        "stats": stats,
        "grid_weeks": grid_weeks
    }
