"""
Unified HTML View for All Shifts Calendar (ปฏิทินกะรวม) with an inline
toggle switch between:
  1. 🗓️ ปฏิทิน (7-Day Monthly Grid + 3:2 PNG Export)
  2. 🃏 การ์ด (Center-Focus Horizontal Card Carousel + Two-Way Date Sync)
"""

from datetime import date
from typing import Dict, Any, Optional
from shift_engine import THAI_MONTHS


def render_calendar_view_html(
    data: Dict[str, Any],
    team: Optional[str] = None,
    view_mode: str = "calendar",
    selected_day: Optional[int] = None
) -> str:
    today = date.today()
    y = data["year"]
    m = data["month"]
    days = data["days"]
    mode = "cards" if view_mode == "cards" else "calendar"

    prev_m = 12 if m == 1 else m - 1
    prev_y = y - 1 if m == 1 else y
    next_m = 1 if m == 12 else m + 1
    next_y = y + 1 if m == 12 else y
    team_param = f"&team={team}" if team else ""

    # Separate Month & Year options
    months_opts = "".join([
        f'<option value="{i}" {"selected" if i == m else ""}>{THAI_MONTHS[i]}</option>'
        for i in range(1, 13)
    ])
    years_opts = "".join([
        f'<option value="{yr}" {"selected" if yr == y else ""}>พ.ศ. {yr + 543} ({yr})</option>'
        for yr in [2026, 2027, 2028, 2029]
    ])

    # Determine initial focused day index for Card View
    initial_idx = 0
    if selected_day is not None:
        for idx, d in enumerate(days):
            if d["day"] == selected_day:
                initial_idx = idx
                break
    else:
        for idx, d in enumerate(days):
            if d["date"] == today.isoformat():
                initial_idx = idx
                break

    initial_day_obj = days[initial_idx] if days else None
    initial_day_num = initial_day_obj["day"] if initial_day_obj else 1
    initial_iso = initial_day_obj["date"] if initial_day_obj else today.isoformat()
    initial_thai = initial_day_obj["thai_date"] if initial_day_obj else ""

    # 1. Build 7-day Calendar Grid cells
    html_cells = ""
    for week in data["grid_weeks"]:
        for d in week:
            in_month = d["in_month"]
            is_today = (d["date"] == today.isoformat())
            day_shift = d["day_shift"]
            night_shift = d["night_shift"]

            classes = ["day-card"]
            if not in_month:
                classes.append("other-month")
            if is_today:
                classes.append("today")

            if team:
                stat = d["team_status"] or ""
                if "Day" in stat:
                    team_badge = f'<div class="badge day">☀️ {stat}</div>'
                elif "Night" in stat:
                    team_badge = f'<div class="badge night">🌙 {stat}</div>'
                else:
                    team_badge = f'<div class="badge off">🏖️ {stat}</div>'
            else:
                off_str = ", ".join(d["off_teams"])
                team_badge = f'<div class="badge off" style="font-size:10px;">🏖️ หยุด: ทีม {off_str}</div>'

            click_attr = f'onclick="openDayInCards({d["day"]})"' if in_month else ""
            html_cells += f"""
            <div class="{' '.join(classes)}" {click_attr} title="คลิกเพื่อดูการ์ดวันที่ {d['day']}">
                <div class="day-top">
                    <span class="day-num">{d['display_day']}</span>
                    {'<span class="today-tag">วันนี้</span>' if is_today else ''}
                </div>
                {team_badge}
                <div class="shift-info">
                    <span class="day-text">☀️ {day_shift}</span>
                    <span class="night-text">🌙 {night_shift}</span>
                </div>
            </div>
            """

    # 2. Build Center-Focus Cards + Day Strip
    cards_html = ""
    dots_html = ""
    for idx, d in enumerate(days):
        is_today = (d["date"] == today.isoformat())
        day_shift = d["day_shift"]
        night_shift = d["night_shift"]
        off_str = ", ".join(f"ทีม {t}" for t in d["off_teams"])
        weekday = d["weekday"]

        banner_cls = "card-banner"
        if is_today:
            banner_cls += " banner-today"
        elif weekday == 6:
            banner_cls += " banner-sun"
        elif weekday == 5:
            banner_cls += " banner-sat"

        team_pill_html = ""
        if team:
            stat = d.get("team_status") or ""
            if "Day" in stat:
                team_pill_html = f'<div class="banner-team-pill pill-day">ทีม {team}: ☀️ {stat}</div>'
            elif "Night" in stat:
                team_pill_html = f'<div class="banner-team-pill pill-night">ทีม {team}: 🌙 {stat}</div>'
            else:
                team_pill_html = f'<div class="banner-team-pill pill-off">ทีม {team}: 🏖️ {stat}</div>'

        cards_html += f"""
        <article class="shift-card {'is-today' if is_today else ''}" data-index="{idx}" data-date="{d['date']}" data-day="{d['day']}" data-thai="{d['thai_date']}" onclick="focusCard({idx})">
            <div class="{banner_cls}">
                <div class="banner-top-row">
                    <span class="banner-weekday">วัน{d['weekday_name']}</span>
                    {'<span class="today-badge">วันนี้</span>' if is_today else f'<span class="banner-month-tag">{data["month_name"]} {data["be_year"]}</span>'}
                </div>
                <div class="banner-day-big">{d['day']}</div>
                <div class="banner-date-sub">{d['thai_date']}</div>
                {team_pill_html}
            </div>
            <div class="card-body">
                <div class="shift-row row-day">
                    <div class="row-left">
                        <span class="row-icon">☀️</span>
                        <div>
                            <div class="row-label">กะเช้า (Day)</div>
                            <div class="row-time">08:00 - 20:00 น.</div>
                        </div>
                    </div>
                    <div class="row-value val-day">{day_shift}</div>
                </div>

                <div class="shift-row row-night">
                    <div class="row-left">
                        <span class="row-icon">🌙</span>
                        <div>
                            <div class="row-label">กะดึก (Night)</div>
                            <div class="row-time">20:00 - 08:00 น.</div>
                        </div>
                    </div>
                    <div class="row-value val-night">{night_shift}</div>
                </div>

                <div class="shift-row row-off">
                    <div class="row-left">
                        <span class="row-icon">🏖️</span>
                        <div>
                            <div class="row-label">วันหยุด / ว่างทำ OT</div>
                            <div class="row-time">พร้อมรับกะแทน</div>
                        </div>
                    </div>
                    <div class="row-value val-off">{off_str}</div>
                </div>
            </div>
        </article>
        """

        dots_html += f"""
        <button class="day-dot {'dot-today' if is_today else ''}" data-index="{idx}" onclick="focusCard({idx})" title="{d['thai_date']}">{d['day']}</button>
        """

    stats_html = ""
    if team and data.get("team_stats"):
        st = data["team_stats"]
        stats_html = f"""
        <div class="stats-bar">
            <span><strong>สถิติทีม {team} เดือนนี้:</strong></span>
            <span class="stat-item day-stat">☀️ กะเช้า: <strong>{st['Day']}</strong> วัน</span>
            <span class="stat-item night-stat">🌙 กะดึก: <strong>{st['Night']}</strong> วัน</span>
            <span class="stat-item off-stat">🏖️ วันหยุด: <strong>{st['OFF']}</strong> วัน</span>
        </div>
        """

    html = f"""
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ตารางกะ - {data['thai_title']}</title>
        <script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
        <style>
            * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
            body {{ background: #F1F5F9; margin: 0; padding: 24px 16px; color: #1E293B; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: #FFFFFF; border-radius: 20px; box-shadow: 0 4px 25px rgba(0,0,0,0.06); padding: 24px; overflow-x: auto; }}

            /* Top Navigation Tabs (2 Clean Tabs) */
            .nav-tabs {{ display: flex; gap: 8px; margin-bottom: 20px; border-bottom: 2px solid #E2E8F0; padding-bottom: 12px; flex-wrap: wrap; }}
            .tab-link {{ text-decoration: none; padding: 8px 18px; border-radius: 10px; font-weight: 600; font-size: 14px; color: #64748B; transition: all 0.2s; }}
            .tab-link:hover {{ background: #F1F5F9; color: #0F172A; }}
            .tab-link.active {{ background: #1E3A8A; color: #FFFFFF; box-shadow: 0 2px 8px rgba(30,58,138,0.25); }}

            /* Header */
            .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #F1F5F9; padding-bottom: 16px; margin-bottom: 16px; flex-wrap: wrap; gap: 12px; }}
            .title-area h1 {{ margin: 0; font-size: 24px; color: #1E3A8A; }}
            .title-area .sub {{ font-size: 13px; color: #64748B; margin-top: 4px; }}
            .nav-links {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
            .nav-links select, .nav-links input[type="date"] {{ padding: 7px 10px; border-radius: 8px; border: 1px solid #CBD5E1; font-size: 13px; font-weight: 600; background: #F8FAFC; color: #1E293B; cursor: pointer; }}
            .nav-links a, .nav-links button.btn-today {{ text-decoration: none; padding: 8px 14px; background: #EEF2F6; color: #334155; border-radius: 8px; font-weight: 600; font-size: 13px; transition: background 0.2s; border: none; cursor: pointer; }}
            .nav-links a:hover, .nav-links button.btn-today:hover {{ background: #E2E8F0; }}
            .nav-links button.btn-today {{ background: #DBEAFE; color: #1D4ED8; }}
            .nav-links button.btn-today:hover {{ background: #BFDBFE; }}

            /* Toolbar */
            .toolbar {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; flex-wrap: wrap; gap: 12px; }}
            .team-filter {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
            .team-filter .label {{ font-size: 13px; font-weight: 600; color: #475569; margin-right: 4px; }}
            .team-filter a {{ text-decoration: none; padding: 6px 14px; border-radius: 20px; font-size: 13px; background: #F1F5F9; color: #475569; font-weight: 500; transition: all 0.2s; }}
            .team-filter a:hover {{ background: #E2E8F0; }}
            .team-filter a.active {{ background: #1E3A8A; color: #FFFFFF; font-weight: 600; box-shadow: 0 2px 6px rgba(30,58,138,0.25); }}

            .toolbar-right {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}

            /* View Mode Segmented Switch */
            .view-switch {{
                display: inline-flex;
                background: #E2E8F0;
                padding: 3px;
                border-radius: 12px;
                gap: 2px;
            }}
            .view-switch-btn {{
                border: none;
                background: transparent;
                color: #475569;
                padding: 6px 14px;
                border-radius: 9px;
                font-size: 13px;
                font-weight: 700;
                cursor: pointer;
                transition: all 0.2s;
                display: inline-flex;
                align-items: center;
                gap: 5px;
            }}
            .view-switch-btn:hover {{ color: #0F172A; }}
            .view-switch-btn.active {{
                background: #FFFFFF;
                color: #1E3A8A;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.12);
            }}

            .btn-save-img {{ padding: 8px 16px; background: #059669; color: #FFFFFF; border: none; border-radius: 8px; font-weight: 600; font-size: 13px; cursor: pointer; transition: background 0.2s; }}
            .btn-save-img:hover {{ background: #047857; }}
            .btn-save-img:disabled {{ opacity: 0.65; cursor: wait; }}

            .active-date-pill {{ display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E3A8A; border-radius: 20px; font-size: 13px; font-weight: 700; }}

            .stats-bar {{ display: flex; gap: 16px; align-items: center; background: #F8FAFC; border: 1px solid #E2E8F0; padding: 10px 16px; border-radius: 10px; font-size: 13px; margin-bottom: 16px; flex-wrap: wrap; }}
            .stat-item {{ padding: 2px 8px; border-radius: 6px; }}
            .day-stat {{ background: #FEF3C7; color: #92400E; }}
            .night-stat {{ background: #E0E7FF; color: #3730A3; }}
            .off-stat {{ background: #D1FAE5; color: #065F46; }}

            .hidden {{ display: none !important; }}

            /* 7-column Calendar Grid */
            .export-header {{ display: none; margin-bottom: 16px; border-bottom: 2px solid #E2E8F0; padding-bottom: 12px; }}
            .export-header h2 {{ margin: 0; font-size: 22px; color: #1E3A8A; }}
            .export-header .export-sub {{ font-size: 13px; color: #64748B; margin-top: 4px; }}

            .calendar-wrapper {{ min-width: 820px; }}
            .weekday-grid {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 8px; margin-bottom: 8px; }}
            .col-header {{ text-align: center; font-weight: 700; font-size: 14px; padding: 10px 0; border-radius: 8px; background: #F8FAFC; color: #334155; }}
            .col-header.sun {{ color: #DC2626; background: #FEE2E2; }}
            .col-header.sat {{ color: #7C3AED; background: #EDE9FE; }}

            .days-grid {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 8px; }}
            .day-card {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 10px; min-height: 115px; display: flex; flex-direction: column; justify-content: space-between; transition: transform 0.1s, box-shadow 0.1s; cursor: pointer; }}
            .day-card:hover {{ transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.06); border-color: #93C5FD; }}
            .day-card.today {{ border: 2px solid #2563EB; background: #F0F7FF; }}
            .day-card.other-month {{ background: #FAFAFA; border: 1px dashed #CBD5E1; opacity: 0.65; cursor: default; }}
            .day-card.other-month:hover {{ transform: none; box-shadow: none; border-color: #CBD5E1; }}

            .day-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
            .day-num {{ font-weight: 700; font-size: 16px; color: #0F172A; }}
            .day-card.other-month .day-num {{ color: #64748B; }}
            .today-tag {{ background: #2563EB; color: #FFFFFF; font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 10px; }}

            .badge {{ font-size: 11px; padding: 4px 8px; border-radius: 6px; font-weight: 700; margin-bottom: 6px; text-align: center; }}
            .badge.day {{ background: #FEF3C7; color: #92400E; border: 1px solid #FDE68A; }}
            .badge.night {{ background: #E0E7FF; color: #3730A3; border: 1px solid #C7D2FE; }}
            .badge.off {{ background: #D1FAE5; color: #065F46; border: 1px solid #A7F3D0; }}

            .shift-info {{ display: flex; flex-direction: column; gap: 4px; font-size: 11px; }}
            .day-text {{ background: #FFFBEB; color: #B45309; padding: 3px 6px; border-radius: 4px; font-weight: 600; border-left: 3px solid #F59E0B; }}
            .night-text {{ background: #EEF2FF; color: #4338CA; padding: 3px 6px; border-radius: 4px; font-weight: 600; border-left: 3px solid #6366F1; }}

            /* Center-Focus Card Carousel */
            .carousel-stage {{
                position: relative;
                background: linear-gradient(135deg, #EFF6FF 0%, #F8FAFC 50%, #EEF2FF 100%);
                border: 1px solid #E2E8F0;
                border-radius: 20px;
                padding: 26px 0 22px 0;
                overflow: hidden;
            }}
            .carousel-nav-btn {{
                position: absolute;
                top: 50%;
                transform: translateY(-50%);
                z-index: 20;
                width: 44px;
                height: 44px;
                border-radius: 50%;
                border: 1px solid #CBD5E1;
                background: rgba(255, 255, 255, 0.95);
                color: #1E3A8A;
                font-size: 18px;
                font-weight: 700;
                cursor: pointer;
                box-shadow: 0 6px 18px rgba(15, 23, 42, 0.12);
                display: flex;
                align-items: center;
                justify-content: center;
                transition: all 0.2s;
            }}
            .carousel-nav-btn:hover {{ background: #1E3A8A; color: #FFFFFF; border-color: #1E3A8A; transform: translateY(-50%) scale(1.06); }}
            .carousel-prev {{ left: 14px; }}
            .carousel-next {{ right: 14px; }}

            .carousel-track {{
                display: flex;
                gap: 10px;
                overflow-x: auto;
                scroll-snap-type: x mandatory;
                scroll-behavior: smooth;
                padding: 26px calc(50% - 165px);
                -ms-overflow-style: none;
                scrollbar-width: none;
                cursor: grab;
                user-select: none;
            }}
            .carousel-track:active {{ cursor: grabbing; }}
            .carousel-track::-webkit-scrollbar {{ display: none; }}

            .shift-card {{
                flex: 0 0 330px;
                scroll-snap-align: center;
                background: #FFFFFF;
                border-radius: 18px;
                border: 1.5px solid #E2E8F0;
                box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
                overflow: hidden;
                transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.3s ease, filter 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
                transform: scale(0.8);
                opacity: 0.45;
                filter: saturate(0.7);
                cursor: pointer;
            }}
            .shift-card.active {{
                transform: scale(1.06);
                opacity: 1;
                filter: none;
                border-color: #60A5FA;
                box-shadow: 0 20px 42px rgba(30, 58, 138, 0.16);
                z-index: 10;
            }}
            .shift-card:hover:not(.active) {{
                opacity: 0.72;
                transform: scale(0.85);
                filter: saturate(0.9);
            }}

            .card-banner {{
                background: linear-gradient(135deg, #47689E 0%, #6D8EC4 100%);
                color: #FFFFFF;
                padding: 18px 20px;
                position: relative;
            }}
            .card-banner.banner-today {{ background: linear-gradient(135deg, #3B82F6 0%, #60A5FA 100%); }}
            .card-banner.banner-sun {{ background: linear-gradient(135deg, #C76868 0%, #DF8B8B 100%); }}
            .card-banner.banner-sat {{ background: linear-gradient(135deg, #7564B5 0%, #9889D1 100%); }}

            .banner-top-row {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
            .banner-weekday {{ font-size: 13px; font-weight: 700; opacity: 0.92; }}
            .banner-month-tag {{ font-size: 11px; background: rgba(255,255,255,0.18); padding: 3px 9px; border-radius: 12px; font-weight: 600; }}
            .today-badge {{ font-size: 11px; background: #FACC15; color: #1E293B; padding: 3px 10px; border-radius: 12px; font-weight: 800; }}
            .banner-day-big {{ font-size: 46px; font-weight: 800; line-height: 1.05; letter-spacing: -1px; margin: 4px 0; }}
            .banner-date-sub {{ font-size: 12px; opacity: 0.88; }}

            .banner-team-pill {{ margin-top: 10px; display: inline-block; padding: 4px 10px; border-radius: 8px; font-size: 12px; font-weight: 700; }}
            .pill-day {{ background: #FEF3C7; color: #92400E; }}
            .pill-night {{ background: #E0E7FF; color: #3730A3; }}
            .pill-off {{ background: #D1FAE5; color: #065F46; }}

            .card-body {{ padding: 16px; display: flex; flex-direction: column; gap: 10px; }}
            .shift-row {{ display: flex; justify-content: space-between; align-items: center; padding: 10px 12px; border-radius: 12px; border-left: 4px solid transparent; }}
            .row-day {{ background: #FFFBEB; border-left-color: #F59E0B; }}
            .row-night {{ background: #EEF2FF; border-left-color: #6366F1; }}
            .row-off {{ background: #ECFDF5; border-left-color: #10B981; }}

            .row-left {{ display: flex; align-items: center; gap: 10px; }}
            .row-icon {{ font-size: 20px; }}
            .row-label {{ font-size: 12px; font-weight: 700; color: #1E293B; }}
            .row-time {{ font-size: 11px; color: #64748B; }}
            .row-value {{ font-size: 14px; font-weight: 800; }}
            .val-day {{ color: #B45309; }}
            .val-night {{ color: #4338CA; }}
            .val-off {{ color: #047857; font-size: 13px; }}

            .day-strip {{ display: flex; gap: 6px; justify-content: center; flex-wrap: wrap; margin-top: 18px; padding: 0 16px; }}
            .day-dot {{ width: 30px; height: 30px; border-radius: 8px; border: 1px solid #CBD5E1; background: #FFFFFF; color: #475569; font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.15s; }}
            .day-dot:hover {{ background: #EFF6FF; border-color: #93C5FD; color: #1E3A8A; }}
            .day-dot.dot-today {{ border-color: #2563EB; color: #2563EB; font-weight: 800; }}
            .day-dot.active {{ background: #1E3A8A; color: #FFFFFF; border-color: #1E3A8A; transform: scale(1.1); box-shadow: 0 2px 6px rgba(30,58,138,0.28); }}

            /* Voice Assistant Bar */
            .voice-bar {{
                background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
                border: 1px solid #BFDBFE;
                border-radius: 14px;
                padding: 12px 16px;
                margin-bottom: 16px;
                display: flex;
                flex-direction: column;
                gap: 10px;
            }}
            .voice-row {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
            .btn-mic {{
                display: inline-flex;
                align-items: center;
                gap: 6px;
                padding: 8px 16px;
                border-radius: 10px;
                border: none;
                background: #2563EB;
                color: #FFFFFF;
                font-size: 13px;
                font-weight: 700;
                cursor: pointer;
                transition: all 0.2s;
                white-space: nowrap;
            }}
            .btn-mic:hover {{ background: #1D4ED8; }}
            .btn-mic.listening {{
                background: #DC2626;
                animation: micPulse 1.2s infinite;
            }}
            @keyframes micPulse {{
                0% {{ box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.55); }}
                70% {{ box-shadow: 0 0 0 10px rgba(220, 38, 38, 0); }}
                100% {{ box-shadow: 0 0 0 0 rgba(220, 38, 38, 0); }}
            }}
            .voice-input {{
                flex: 1;
                min-width: 210px;
                padding: 8px 12px;
                border: 1px solid #CBD5E1;
                border-radius: 10px;
                font-size: 13px;
                background: #FFFFFF;
                color: #1E293B;
            }}
            .voice-input:focus {{ outline: 2px solid #93C5FD; border-color: #3B82F6; }}
            .btn-voice-send {{
                padding: 8px 14px;
                border-radius: 10px;
                border: 1px solid #CBD5E1;
                background: #FFFFFF;
                color: #1E3A8A;
                font-size: 13px;
                font-weight: 700;
                cursor: pointer;
            }}
            .btn-voice-send:hover {{ background: #EFF6FF; }}
            .btn-tts-toggle {{
                padding: 8px 12px;
                border-radius: 10px;
                border: 1px solid #CBD5E1;
                background: #FFFFFF;
                color: #334155;
                font-size: 12px;
                font-weight: 600;
                cursor: pointer;
                white-space: nowrap;
            }}
            .btn-tts-toggle.muted {{ color: #94A3B8; background: #F1F5F9; }}
            .voice-reply {{
                display: none;
                background: #FFFFFF;
                border: 1px solid #DBEAFE;
                border-left: 4px solid #2563EB;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 13px;
                color: #1E293B;
                justify-content: space-between;
                align-items: center;
                gap: 10px;
                flex-wrap: wrap;
            }}
            .voice-reply.show {{ display: flex; }}
            .voice-jump-btn {{
                padding: 6px 12px;
                border-radius: 8px;
                background: #1E3A8A;
                color: #FFFFFF;
                text-decoration: none;
                font-size: 12px;
                font-weight: 700;
                white-space: nowrap;
            }}
            .voice-jump-btn:hover {{ background: #1D4ED8; }}

            @media (max-width: 600px) {{
                .shift-card {{ flex: 0 0 285px; }}
                .carousel-track {{ padding: 16px calc(50% - 142px); gap: 10px; }}
                .carousel-nav-btn {{ width: 36px; height: 36px; font-size: 15px; }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <!-- 2 Clean Top Tabs -->
            <div class="nav-tabs">
                <a href="/calendar?year={y}&month={m}{team_param}" class="tab-link active">🗓️ ปฏิทินกะรวม (All Shifts)</a>
                <a href="/support-calendar?year={y}&month={m}" class="tab-link">👥 ตารางเสริมกะ ทีม A (Support Shifts)</a>
            </div>

            <div class="header">
                <div class="title-area">
                    <h1>🗓️ ตารางกะ {data['thai_title']}</h1>
                    <div class="sub">4 กลุ่ม 2 ผลัด วงรอบ 8 วัน (กะเช้า 08:00 - 20:00 น. / กะดึก 20:00 - 08:00 น.)</div>
                </div>
                <div class="nav-links">
                    <input type="date" id="syncDatePicker" class="{'hidden' if mode != 'cards' else ''}" value="{initial_iso}" onchange="onPickDate(this.value)" title="เลือกวันที่ที่ต้องการดู">
                    <select id="calMonth" onchange="onCalJump()">
                        {months_opts}
                    </select>
                    <select id="calYear" onchange="onCalJump()">
                        {years_opts}
                    </select>
                    <a id="prevMonthLink" href="/calendar?year={prev_y}&month={prev_m}&view={mode}{team_param}">◀ เดือนก่อน</a>
                    <button type="button" class="btn-today" onclick="jumpToToday()">📍 วันนี้</button>
                    <a id="nextMonthLink" href="/calendar?year={next_y}&month={next_m}&view={mode}{team_param}">เดือนหน้า ▶</a>
                </div>
            </div>

            <div class="toolbar">
                <div class="team-filter">
                    <span class="label">เลือกทีม:</span>
                    <a class="team-link {'active' if not team else ''}" data-team="" href="/calendar?year={y}&month={m}&view={mode}&day={initial_day_num}">ทั้งหมด</a>
                    <a class="team-link {'active' if team == 'A' else ''}" data-team="A" href="/calendar?year={y}&month={m}&view={mode}&day={initial_day_num}&team=A">ทีม A</a>
                    <a class="team-link {'active' if team == 'B' else ''}" data-team="B" href="/calendar?year={y}&month={m}&view={mode}&day={initial_day_num}&team=B">ทีม B</a>
                    <a class="team-link {'active' if team == 'C' else ''}" data-team="C" href="/calendar?year={y}&month={m}&view={mode}&day={initial_day_num}&team=C">ทีม C</a>
                    <a class="team-link {'active' if team == 'D' else ''}" data-team="D" href="/calendar?year={y}&month={m}&view={mode}&day={initial_day_num}&team=D">ทีม D</a>
                </div>

                <div class="toolbar-right">
                    <div class="active-date-pill {'hidden' if mode != 'cards' else ''}" id="activeDatePill">📅 {initial_thai}</div>

                    <!-- Segmented Toggle Switch: Calendar Grid vs Shift Cards -->
                    <div class="view-switch" role="tablist" aria-label="เลือกรูปแบบการแสดงผล">
                        <button type="button" id="btnModeCalendar" class="view-switch-btn {'active' if mode == 'calendar' else ''}" onclick="setViewMode('calendar')">🗓️ ปฏิทิน</button>
                        <button type="button" id="btnModeCards" class="view-switch-btn {'active' if mode == 'cards' else ''}" onclick="setViewMode('cards')">🃏 การ์ด</button>
                    </div>

                    <button id="btnSaveCalImg" class="btn-save-img {'hidden' if mode != 'calendar' else ''}" onclick="saveCalImage()">📸 บันทึกรูปภาพ</button>
                </div>
            </div>

            <!-- Voice Assistant Bar (Gemini AI Audio) -->
            <div class="voice-bar" id="voiceBar">
                <div class="voice-row">
                    <button type="button" id="btnMic" class="btn-mic" onclick="toggleVoiceListen()">🎤 พูดถาม AI</button>
                    <input type="text" id="voiceInput" class="voice-input" placeholder='กดไมค์แล้วพูด หรือพิมพ์ถาม AI เช่น "วันที่ 15 เดือนมีนากะอะไร", "อีก 5 วันทีมเอเข้ากะไหน"' onkeydown="if(event.key==='Enter') runVoiceQuery()">
                    <button type="button" class="btn-voice-send" onclick="runVoiceQuery()">ถาม AI</button>
                    <button type="button" id="btnTtsToggle" class="btn-tts-toggle" onclick="toggleTts()" title="เปิด/ปิดเสียงอ่านคำตอบ">🔊 เสียงตอบ: เปิด</button>
                </div>
                <div class="voice-reply" id="voiceReplyBox">
                    <span id="voiceReplyText"></span>
                    <a id="voiceJumpLink" class="voice-jump-btn hidden" href="#">👉 เปิดดูการ์ดวันนี้</a>
                </div>
            </div>

            <!-- Mode 1: 7-Day Monthly Calendar Grid -->
            <div id="calendarExportArea" class="{'hidden' if mode != 'calendar' else ''}">
                <div class="export-header">
                    <h2>🗓️ ตารางกะ {data['thai_title']}{f' (ทีม {team})' if team else ''}</h2>
                    <div class="export-sub">4 กลุ่ม 2 ผลัด วงรอบ 8 วัน (กะเช้า 08:00 - 20:00 น. / กะดึก 20:00 - 08:00 น.)</div>
                </div>

                {stats_html}

                <div class="calendar-wrapper">
                    <div class="weekday-grid">
                        <div class="col-header sun">อาทิตย์</div>
                        <div class="col-header">จันทร์</div>
                        <div class="col-header">อังคาร</div>
                        <div class="col-header">พุธ</div>
                        <div class="col-header">พฤหัสบดี</div>
                        <div class="col-header">ศุกร์</div>
                        <div class="col-header sat">เสาร์</div>
                    </div>
                    <div class="days-grid">
                        {html_cells}
                    </div>
                </div>
            </div>

            <!-- Mode 2: Center-Focus Horizontal Card Carousel -->
            <div id="cardsViewArea" class="{'hidden' if mode != 'cards' else ''}">
                {stats_html}

                <div class="carousel-stage">
                    <button class="carousel-nav-btn carousel-prev" onclick="stepCard(-1)" aria-label="วันก่อนหน้า">◀</button>
                    <div class="carousel-track" id="carouselTrack">
                        {cards_html}
                    </div>
                    <button class="carousel-nav-btn carousel-next" onclick="stepCard(1)" aria-label="วันถัดไป">▶</button>

                    <div class="day-strip" id="dayStrip">
                        {dots_html}
                    </div>
                </div>
            </div>
        </div>

        <script>
            const currentYear = {y};
            const currentMonth = {m};
            const prevYear = {prev_y};
            const prevMonth = {prev_m};
            const nextYear = {next_y};
            const nextMonth = {next_m};
            const currentTeam = "{team or ''}";
            let viewMode = "{mode}";

            const calendarArea = document.getElementById("calendarExportArea");
            const cardsArea = document.getElementById("cardsViewArea");
            const btnModeCalendar = document.getElementById("btnModeCalendar");
            const btnModeCards = document.getElementById("btnModeCards");
            const btnSaveCalImg = document.getElementById("btnSaveCalImg");
            const syncDatePicker = document.getElementById("syncDatePicker");
            const activeDatePill = document.getElementById("activeDatePill");
            const teamLinks = Array.from(document.querySelectorAll(".team-link"));
            const prevMonthLink = document.getElementById("prevMonthLink");
            const nextMonthLink = document.getElementById("nextMonthLink");

            const track = document.getElementById("carouselTrack");
            const cards = Array.from(document.querySelectorAll(".shift-card"));
            const dots = Array.from(document.querySelectorAll(".day-dot"));
            let activeIndex = {initial_idx};

            function buildUrl(yr, mo, dy, tm, vm) {{
                let url = "/calendar?year=" + yr + "&month=" + mo + "&view=" + vm;
                if (vm === "cards" && dy) url += "&day=" + dy;
                if (tm) url += "&team=" + tm;
                return url;
            }}

            function syncLinksAndUrl() {{
                const activeCard = cards[activeIndex];
                const dayNum = activeCard ? activeCard.dataset.day : 1;

                teamLinks.forEach(a => {{
                    a.href = buildUrl(currentYear, currentMonth, dayNum, a.dataset.team, viewMode);
                }});
                if (prevMonthLink) prevMonthLink.href = buildUrl(prevYear, prevMonth, null, currentTeam, viewMode);
                if (nextMonthLink) nextMonthLink.href = buildUrl(nextYear, nextMonth, null, currentTeam, viewMode);

                const newUrl = buildUrl(currentYear, currentMonth, dayNum, currentTeam, viewMode);
                window.history.replaceState(null, "", newUrl);
            }}

            function setViewMode(mode) {{
                viewMode = mode === "cards" ? "cards" : "calendar";
                const isCards = viewMode === "cards";

                calendarArea.classList.toggle("hidden", isCards);
                cardsArea.classList.toggle("hidden", !isCards);
                btnModeCalendar.classList.toggle("active", !isCards);
                btnModeCards.classList.toggle("active", isCards);

                btnSaveCalImg.classList.toggle("hidden", isCards);
                syncDatePicker.classList.toggle("hidden", !isCards);
                activeDatePill.classList.toggle("hidden", !isCards);

                if (isCards) {{
                    requestAnimationFrame(() => focusCard(activeIndex, false));
                }} else {{
                    syncLinksAndUrl();
                }}
            }}

            function openDayInCards(dayNum) {{
                const idx = cards.findIndex(c => Number(c.dataset.day) === Number(dayNum));
                if (idx !== -1) activeIndex = idx;
                setViewMode("cards");
            }}

            function onCalJump() {{
                const mo = document.getElementById("calMonth").value;
                const yr = document.getElementById("calYear").value;
                window.location.href = buildUrl(yr, mo, null, currentTeam, viewMode);
            }}

            function onPickDate(isoStr) {{
                if (!isoStr) return;
                const parts = isoStr.split("-").map(Number);
                if (parts.length !== 3) return;
                const [py, pm, pd] = parts;
                if (py === currentYear && pm === currentMonth) {{
                    const idx = cards.findIndex(c => Number(c.dataset.day) === pd);
                    if (idx !== -1) {{
                        focusCard(idx, true);
                        return;
                    }}
                }}
                window.location.href = buildUrl(py, pm, pd, currentTeam, "cards");
            }}

            function jumpToToday() {{
                const now = new Date();
                const ty = now.getFullYear();
                const tm = now.getMonth() + 1;
                const td = now.getDate();
                if (ty === currentYear && tm === currentMonth) {{
                    if (viewMode === "cards") {{
                        const idx = cards.findIndex(c => Number(c.dataset.day) === td);
                        if (idx !== -1) focusCard(idx, true);
                    }}
                    return;
                }}
                window.location.href = buildUrl(ty, tm, td, currentTeam, viewMode);
            }}

            function setActiveUI(idx) {{
                activeIndex = Math.max(0, Math.min(cards.length - 1, idx));
                cards.forEach((c, i) => c.classList.toggle("active", i === activeIndex));
                dots.forEach((d, i) => d.classList.toggle("active", i === activeIndex));

                const activeCard = cards[activeIndex];
                if (activeCard) {{
                    const isoDate = activeCard.dataset.date;
                    const thaiDate = activeCard.dataset.thai;
                    if (syncDatePicker && syncDatePicker.value !== isoDate) {{
                        syncDatePicker.value = isoDate;
                    }}
                    if (activeDatePill) {{
                        activeDatePill.textContent = "📅 " + thaiDate;
                    }}
                    if (viewMode === "cards") {{
                        syncLinksAndUrl();
                    }}
                }}
            }}

            function focusCard(idx, smooth = true) {{
                const targetIdx = Math.max(0, Math.min(cards.length - 1, idx));
                const card = cards[targetIdx];
                if (!card) return;
                setActiveUI(targetIdx);
                const leftPos = card.offsetLeft - (track.clientWidth / 2) + (card.clientWidth / 2);
                track.scrollTo({{ left: leftPos, behavior: smooth ? "smooth" : "instant" }});
            }}

            function stepCard(delta) {{
                focusCard(activeIndex + delta, true);
            }}

            let scrollRaf = null;
            track.addEventListener("scroll", () => {{
                if (viewMode !== "cards") return;
                if (scrollRaf) cancelAnimationFrame(scrollRaf);
                scrollRaf = requestAnimationFrame(() => {{
                    const center = track.scrollLeft + track.clientWidth / 2;
                    let closestIdx = 0;
                    let minDist = Infinity;
                    cards.forEach((card, i) => {{
                        const cardCenter = card.offsetLeft + card.clientWidth / 2;
                        const dist = Math.abs(center - cardCenter);
                        if (dist < minDist) {{
                            minDist = dist;
                            closestIdx = i;
                        }}
                    }});
                    setActiveUI(closestIdx);
                }});
            }});

            document.addEventListener("keydown", (e) => {{
                if (viewMode !== "cards") return;
                if (e.key === "ArrowLeft") {{
                    e.preventDefault();
                    stepCard(-1);
                }} else if (e.key === "ArrowRight") {{
                    e.preventDefault();
                    stepCard(1);
                }}
            }});

            let isDown = false;
            let startX = 0;
            let startScrollLeft = 0;
            track.addEventListener("mousedown", (e) => {{
                isDown = true;
                startX = e.pageX - track.offsetLeft;
                startScrollLeft = track.scrollLeft;
            }});
            window.addEventListener("mouseup", () => {{ isDown = false; }});
            track.addEventListener("mousemove", (e) => {{
                if (!isDown) return;
                e.preventDefault();
                const x = e.pageX - track.offsetLeft;
                const walk = (x - startX) * 1.4;
                track.scrollLeft = startScrollLeft - walk;
            }});

            window.addEventListener("load", () => {{
                if (viewMode === "cards") {{
                    focusCard(activeIndex, false);
                }}
                // Restore pending voice reply after navigating to the target calendar/card
                try {{
                    const raw = sessionStorage.getItem("pendingVoiceResult");
                    if (raw) {{
                        sessionStorage.removeItem("pendingVoiceResult");
                        const pending = JSON.parse(raw);
                        if (pending.query) voiceInput.value = pending.query;
                        if (pending.display_reply) {{
                            voiceReplyBox.classList.add("show");
                            voiceReplyText.textContent = "🤖 " + pending.display_reply;
                            voiceJumpLink.classList.add("hidden");
                        }}
                        if (pending.spoken_reply && ttsEnabled) {{
                            setTimeout(() => speakThai(pending.spoken_reply), 200);
                        }}
                    }}
                }} catch (e) {{}}
            }});

            // =========================
            // Gemini AI Voice Assistant (MediaRecorder -> /api/ai-voice + TTS)
            // =========================
            let mediaRecorder = null;
            let mediaStream = null;
            let audioChunks = [];
            let isRecording = false;
            let recordSeconds = 0;
            let recordTimer = null;
            let ttsEnabled = localStorage.getItem("shift_tts_enabled") !== "false";

            const btnMic = document.getElementById("btnMic");
            const voiceInput = document.getElementById("voiceInput");
            const btnTtsToggle = document.getElementById("btnTtsToggle");
            const voiceReplyBox = document.getElementById("voiceReplyBox");
            const voiceReplyText = document.getElementById("voiceReplyText");
            const voiceJumpLink = document.getElementById("voiceJumpLink");

            function syncTtsButtonUI() {{
                btnTtsToggle.classList.toggle("muted", !ttsEnabled);
                btnTtsToggle.textContent = ttsEnabled ? "🔊 เสียงตอบ: เปิด" : "🔇 เสียงตอบ: ปิด";
            }}
            syncTtsButtonUI();

            function toggleTts() {{
                ttsEnabled = !ttsEnabled;
                localStorage.setItem("shift_tts_enabled", ttsEnabled ? "true" : "false");
                syncTtsButtonUI();
                if (!ttsEnabled && window.speechSynthesis) {{
                    window.speechSynthesis.cancel();
                }}
            }}

            function speakThai(text, onDone) {{
                if (!ttsEnabled || !("speechSynthesis" in window)) {{
                    if (onDone) onDone();
                    return;
                }}
                window.speechSynthesis.cancel();
                const utter = new SpeechSynthesisUtterance(text);
                utter.lang = "th-TH";
                utter.rate = 1.02;
                const voices = window.speechSynthesis.getVoices();
                const thVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith("th"));
                if (thVoice) utter.voice = thVoice;
                utter.onend = () => {{ if (onDone) onDone(); }};
                utter.onerror = () => {{ if (onDone) onDone(); }};
                window.speechSynthesis.speak(utter);
            }}

            function pickAudioMimeType() {{
                const candidates = [
                    "audio/webm;codecs=opus",
                    "audio/webm",
                    "audio/mp4",
                    "audio/ogg;codecs=opus"
                ];
                if (typeof MediaRecorder !== "undefined" && MediaRecorder.isTypeSupported) {{
                    for (const mime of candidates) {{
                        if (MediaRecorder.isTypeSupported(mime)) return mime;
                    }}
                }}
                return "";
            }}

            function handleVoiceResult(queryText, result) {{
                const finalQuery = (result.transcript || queryText || "").trim();
                if (finalQuery) voiceInput.value = finalQuery;

                voiceReplyBox.classList.add("show");
                voiceReplyText.textContent = "🤖 " + (result.display_reply || "");
                voiceJumpLink.classList.add("hidden");

                const nav = result.navigate;
                if (nav) {{
                    const targetTeam = nav.team !== null && nav.team !== undefined ? nav.team : currentTeam;
                    const targetView = nav.view || "cards";
                    const targetUrl = buildUrl(nav.year, nav.month, nav.day, targetTeam, targetView);

                    const sameMonthAndTeam = (
                        nav.year === currentYear &&
                        nav.month === currentMonth &&
                        (targetTeam || "") === (currentTeam || "")
                    );

                    if (sameMonthAndTeam) {{
                        // Same month & team: update calendar/card view FIRST, then speak
                        if (nav.day) {{
                            const idx = cards.findIndex(c => Number(c.dataset.day) === Number(nav.day));
                            if (idx !== -1) activeIndex = idx;
                        }}
                        setViewMode(targetView);
                        if (ttsEnabled) {{
                            setTimeout(() => speakThai(result.spoken_reply), 150);
                        }}
                    }} else {{
                        // Different month/year or team: navigate to target calendar FIRST, then speak on load
                        try {{
                            sessionStorage.setItem("pendingVoiceResult", JSON.stringify({{
                                query: finalQuery,
                                display_reply: result.display_reply,
                                spoken_reply: result.spoken_reply
                            }}));
                        }} catch (e) {{}}
                        window.location.href = targetUrl;
                    }}
                }} else if (ttsEnabled && result.spoken_reply) {{
                    speakThai(result.spoken_reply);
                }}
            }}

            async function sendRecordedAudio(blob, mimeType) {{
                voiceReplyBox.classList.add("show");
                voiceReplyText.textContent = "⏳ Gemini AI กำลังฟังและค้นหากะ...";
                voiceJumpLink.classList.add("hidden");
                btnMic.disabled = true;
                btnMic.textContent = "⏳ AI กำลังวิเคราะห์...";

                try {{
                    const ext = mimeType.includes("mp4") ? "m4a" : (mimeType.includes("ogg") ? "ogg" : "webm");
                    const formData = new FormData();
                    formData.append("audio", blob, "voice." + ext);

                    const res = await fetch("/api/ai-voice", {{
                        method: "POST",
                        body: formData
                    }});
                    const result = await res.json();
                    handleVoiceResult("", result);
                }} catch (e) {{
                    console.error(e);
                    voiceReplyText.textContent = "❌ เกิดข้อผิดพลาดในการส่งเสียงไปหา AI";
                }} finally {{
                    btnMic.disabled = false;
                    btnMic.textContent = "🎤 พูดถาม AI";
                }}
            }}

            function stopRecording() {{
                if (recordTimer) {{
                    clearInterval(recordTimer);
                    recordTimer = null;
                }}
                if (mediaRecorder && isRecording) {{
                    isRecording = false;
                    btnMic.classList.remove("listening");
                    try {{ mediaRecorder.stop(); }} catch (e) {{}}
                }}
            }}

            async function toggleVoiceListen() {{
                if (isRecording) {{
                    stopRecording();
                    return;
                }}

                if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {{
                    alert("เบราว์เซอร์นี้ไม่รองรับการอัดเสียงจากไมโครโฟน กรุณาพิมพ์คำถามในช่องข้างๆ ได้เลยครับ");
                    voiceInput.focus();
                    return;
                }}

                try {{
                    if (window.speechSynthesis) window.speechSynthesis.cancel();
                    mediaStream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
                    const mimeType = pickAudioMimeType();
                    mediaRecorder = mimeType ? new MediaRecorder(mediaStream, {{ mimeType }}) : new MediaRecorder(mediaStream);
                    audioChunks = [];

                    mediaRecorder.ondataavailable = (e) => {{
                        if (e.data && e.data.size > 0) audioChunks.push(e.data);
                    }};

                    mediaRecorder.onstop = () => {{
                        if (mediaStream) {{
                            mediaStream.getTracks().forEach(t => t.stop());
                            mediaStream = null;
                        }}
                        const actualMime = mediaRecorder.mimeType || mimeType || "audio/webm";
                        const audioBlob = new Blob(audioChunks, {{ type: actualMime }});
                        if (audioBlob.size > 500) {{
                            sendRecordedAudio(audioBlob, actualMime);
                        }} else {{
                            btnMic.textContent = "🎤 พูดถาม AI";
                        }}
                    }};

                    mediaRecorder.start();
                    isRecording = true;
                    recordSeconds = 0;
                    btnMic.classList.add("listening");
                    btnMic.textContent = "⏹️ กำลังอัด 0s... (กดเพื่อส่ง)";

                    recordTimer = setInterval(() => {{
                        recordSeconds += 1;
                        btnMic.textContent = "⏹️ กำลังอัด " + recordSeconds + "s... (กดเพื่อส่ง)";
                        if (recordSeconds >= 15) {{
                            stopRecording();
                        }}
                    }}, 1000);
                }} catch (err) {{
                    console.error(err);
                    alert("ไม่สามารถเข้าถึงไมโครโฟนได้ กรุณาอนุญาตสิทธิ์ไมโครโฟนในเบราว์เซอร์ครับ");
                    btnMic.classList.remove("listening");
                    btnMic.textContent = "🎤 พูดถาม AI";
                }}
            }}

            async function runVoiceQuery(overrideText) {{
                const query = (overrideText !== undefined ? overrideText : voiceInput.value).trim();
                if (!query) return;

                voiceReplyBox.classList.add("show");
                voiceReplyText.textContent = "⏳ AI กำลังค้นหาคำตอบ...";
                voiceJumpLink.classList.add("hidden");

                try {{
                    const res = await fetch("/api/voice-query?text=" + encodeURIComponent(query));
                    const result = await res.json();
                    handleVoiceResult(query, result);
                }} catch (e) {{
                    console.error(e);
                    voiceReplyText.textContent = "❌ เกิดข้อผิดพลาดในการเชื่อมต่อ";
                }}
            }}

            async function saveCalImage() {{
                const btn = document.getElementById("btnSaveCalImg");
                const area = document.getElementById("calendarExportArea");
                if (typeof html2canvas === "undefined") {{
                    alert("ไม่สามารถโหลดตัวสร้างรูปภาพได้ กรุณาตรวจสอบการเชื่อมต่ออินเทอร์เน็ต");
                    return;
                }}
                const origText = btn.innerText;
                btn.disabled = true;
                btn.innerText = "⏳ กำลังสร้างรูป...";

                try {{
                    const targetW = 1500;
                    const targetH = 1000;

                    const canvas = await html2canvas(area, {{
                        scale: 2,
                        width: targetW,
                        height: targetH,
                        windowWidth: targetW + 100,
                        windowHeight: targetH + 100,
                        backgroundColor: "#FFFFFF",
                        useCORS: true,
                        onclone: (clonedDoc) => {{
                            clonedDoc.body.style.padding = "0";
                            clonedDoc.body.style.margin = "0";
                            clonedDoc.body.style.background = "#FFFFFF";

                            const container = clonedDoc.querySelector(".container");
                            if (container) {{
                                container.style.maxWidth = "none";
                                container.style.width = targetW + "px";
                                container.style.padding = "0";
                                container.style.margin = "0";
                                container.style.boxShadow = "none";
                                container.style.borderRadius = "0";
                                container.style.overflow = "visible";
                            }}

                            const clonedArea = clonedDoc.getElementById("calendarExportArea");
                            clonedArea.style.width = targetW + "px";
                            clonedArea.style.height = targetH + "px";
                            clonedArea.style.padding = "20px 24px";
                            clonedArea.style.background = "#FFFFFF";
                            clonedArea.style.display = "flex";
                            clonedArea.style.flexDirection = "column";
                            clonedArea.style.boxSizing = "border-box";

                            const expHeader = clonedArea.querySelector(".export-header");
                            if (expHeader) {{
                                expHeader.style.display = "flex";
                                expHeader.style.justifyContent = "space-between";
                                expHeader.style.alignItems = "baseline";
                                expHeader.style.marginBottom = "10px";
                                expHeader.style.paddingBottom = "8px";
                            }}

                            const wrapper = clonedArea.querySelector(".calendar-wrapper");
                            if (wrapper) {{
                                wrapper.style.minWidth = "0";
                                wrapper.style.width = "100%";
                                wrapper.style.flex = "1";
                                wrapper.style.display = "flex";
                                wrapper.style.flexDirection = "column";
                            }}

                            const wGrid = clonedArea.querySelector(".weekday-grid");
                            if (wGrid) {{
                                wGrid.style.marginBottom = "6px";
                            }}

                            const daysGrid = clonedArea.querySelector(".days-grid");
                            if (daysGrid) {{
                                daysGrid.style.flex = "1";
                                daysGrid.style.gridAutoRows = "1fr";
                                daysGrid.style.gap = "6px";
                            }}

                            clonedArea.querySelectorAll(".day-card").forEach(card => {{
                                card.style.minHeight = "0";
                                card.style.height = "100%";
                                card.style.padding = "8px 10px";
                            }});
                        }}
                    }});

                    const link = document.createElement("a");
                    link.download = "ตารางกะ_{f'ทีม{team}_' if team else ''}{data['month_name']}_{data['be_year']}.png";
                    link.href = canvas.toDataURL("image/png");
                    link.click();
                }} catch (e) {{
                    console.error(e);
                    alert("เกิดข้อผิดพลาดในการบันทึกรูปภาพ");
                }} finally {{
                    btn.disabled = false;
                    btn.innerText = origText;
                }}
            }}
        </script>
    </body>
    </html>
    """
    return html
