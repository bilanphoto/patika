"""
Comprehensive test script for Shift Calendar Engine, Date Parser, and API endpoints.
"""

from datetime import date
from shift_engine import get_shift_for_date, get_ot_candidates, get_team_schedule, get_month_schedule
from date_parser import parse_user_intent
from flex_messages import (
    build_shift_flex_message,
    build_ot_flex_message,
    build_team_schedule_flex,
    build_help_flex_message,
    build_month_flex_carousel
)


def run_tests():
    print("=== 1. Testing Shift Calculation for 15 Jan 2570 (2027-01-15) ===")
    target = date(2027, 1, 15)
    shift = get_shift_for_date(target)
    print(f"Date: {shift['thai_date']}")
    print(f"Day shift: {shift['day_shift']['code']} ({shift['day_shift']['time']})")
    print(f"Night shift: {shift['night_shift']['code']} ({shift['night_shift']['time']})")
    print(f"Off teams (OT Candidates): {shift['off_teams']}")
    assert shift['day_shift']['code'] == 'D Day 1'
    assert shift['night_shift']['code'] == 'C Night 2'
    assert shift['off_teams'] == ['A', 'B']
    print(">> Shift check PASSED!\n")

    print("=== 2. Testing Date Parser & Intent Recognition ===")
    test_phrases = [
        ("วันที่ 15  มหราคม 70 เป็นกะอะไร", "CHECK_SHIFT", date(2027, 1, 15)),
        ("15 ม.ค. 70 กะอะไร", "CHECK_SHIFT", date(2027, 1, 15)),
        ("หาคนทำ OT 15 มกรา 70", "FIND_OT", date(2027, 1, 15)),
        ("ตารางกะ A สัปดาห์นี้", "CHECK_TEAM", None),
        ("ตารางเดือนนี้", "CHECK_MONTH", None),
        ("ขอวิธีใช้หน่อย", "HELP", None)
    ]
    for phrase, expected_intent, expected_date in test_phrases:
        parsed = parse_user_intent(phrase, current_date=date(2026, 11, 9))
        print(f"Query: '{phrase}' -> Intent: {parsed['intent']}, Date: {parsed.get('target_date')}")
        assert parsed['intent'] == expected_intent
        if expected_date:
            assert parsed.get('target_date') == expected_date
    print(">> Date parser & intent check PASSED!\n")

    print("=== 3. Testing Flex Message Generation ===")
    flex_shift = build_shift_flex_message(shift)
    assert flex_shift['type'] == 'flex'
    assert 'contents' in flex_shift

    ot_data = get_ot_candidates(target)
    flex_ot = build_ot_flex_message(ot_data)
    assert flex_ot['type'] == 'flex'

    sched = get_team_schedule('A', date(2026, 11, 1), 7)
    flex_sched = build_team_schedule_flex('A', sched)
    assert flex_sched['type'] == 'flex'

    m_data = get_month_schedule(2026, 11, team="A")
    assert m_data["num_days"] == 30
    assert len(m_data["weeks"]) > 0
    flex_month = build_month_flex_carousel(m_data)
    assert flex_month['type'] == 'flex'
    assert flex_month['contents']['type'] == 'carousel'

    flex_help = build_help_flex_message()
    assert flex_help['type'] == 'flex'
    print(">> All Flex messages generated cleanly!\n")

    print("=== 4. Testing Webhook & FastAPI Simulation ===")
    from main import root, api_shift, api_ot, api_team, api_month, api_simulate_chat

    res_root = root()
    assert res_root["status"] == "online"

    res_shift = api_shift(date_str="2027-01-15")
    assert res_shift["day_shift"]["code"] == "D Day 1"

    res_ot = api_ot(date_str="2027-01-15")
    assert res_ot["available_teams"] == ["A", "B"]

    res_month = api_month(year=2026, month=11)
    assert res_month["num_days"] == 30

    res_chat = api_simulate_chat(message="15 มกราคม 70 กะอะไร")
    assert res_chat["intent"] == "CHECK_SHIFT"
    assert res_chat["data"]["day_shift"]["code"] == "D Day 1"

    res_chat_m = api_simulate_chat(message="ตารางเดือนนี้")
    assert res_chat_m["intent"] == "CHECK_MONTH"
    assert "weeks" in res_chat_m["data"]

    print(">> API endpoints PASSED!\n")
    print("ALL TESTS PASSED SUCCESSFULLY! 🚀")


if __name__ == "__main__":
    run_tests()
