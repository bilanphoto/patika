"""
HTML View generator for Support Shift Calendar (ตารางเสริมกะ).
Includes interactive dropdowns for assigning staff (OAT, TOM, LIK),
instant auto-saving via fetch, and workload stats.
"""

import json
from typing import Dict, Any, List
from datetime import date
from shift_engine import THAI_MONTHS


def render_support_calendar_html(data: Dict[str, Any]) -> str:
    y = data["year"]
    m = data["month"]
    team = data["team"]
    members = data["members"]
    stats = data["stats"]
    grid_weeks = data["grid_weeks"]

    prev_m = 12 if m == 1 else m - 1
    prev_y = y - 1 if m == 1 else y
    next_m = 1 if m == 12 else m + 1
    next_y = y + 1 if m == 12 else y

    # Generate options for member dropdown
    def member_options(selected_name: str) -> str:
        opts = ['<option value="">- ว่าง -</option>']
        for name in members:
            sel = 'selected' if name == selected_name else ''
            opts.append(f'<option value="{name}" {sel}>{name}</option>')
        return "\n".join(opts)

    # Build calendar grid cells
    cells_html = ""
    for week in grid_weeks:
        for day in week:
            in_month = day["in_month"]
            is_off = day["is_off"]
            main_code = day["main_code"]
            main_label = day["main_label"]
            d_str = day["date"]

            classes = ["day-cell"]
            if not in_month:
                classes.append("other-month")
            if day.get("is_today"):
                classes.append("today")

            # Main Shift Badge
            if main_code == "OM01":
                main_badge = """
                <div class="shift-badge day-shift">
                    <div class="shift-title">OM01</div>
                    <div class="shift-sub">(08:00 - 20:00)</div>
                </div>
                """
            elif main_code == "ON01":
                main_badge = """
                <div class="shift-badge night-shift">
                    <div class="shift-title">ON01</div>
                    <div class="shift-sub">(20:00 - 08:00)</div>
                </div>
                """
            else:
                main_badge = '<div class="off-label">หยุด</div>'

            # Support Slots (Dropdowns with strictly aligned 2-slot grid)
            # Row 1 is ALWAYS for 'D เช้า'
            if day.get("has_support_d_slot"):
                support_d_html = f"""
                <div class="support-slot slot-d" title="เสริมกะ D เช้า (08:00 - 20:00)">
                    <span class="slot-tag d-tag">D เช้า:</span>
                    <select class="member-select select-d" onchange="saveAssignment('{d_str}', 'support_d_day', this.value)">
                        {member_options(day.get('support_d_day') or '')}
                    </select>
                </div>
                """
            else:
                support_d_html = '<div class="support-slot slot-placeholder"></div>'

            # Row 2 is ALWAYS for 'B ดึก'
            if day.get("has_support_b_slot"):
                support_b_html = f"""
                <div class="support-slot slot-b" title="เสริมกะ B ดึก (20:00 - 08:00)">
                    <span class="slot-tag b-tag">B ดึก:</span>
                    <select class="member-select select-b" onchange="saveAssignment('{d_str}', 'support_b_night', this.value)">
                        {member_options(day.get('support_b_night') or '')}
                    </select>
                </div>
                """
            else:
                support_b_html = '<div class="support-slot slot-placeholder"></div>'

            cells_html += f"""
            <div class="{' '.join(classes)}" id="cell-{d_str}">
                <div class="cell-top">
                    <span class="day-number">{day['display_day']}</span>
                    {'<span class="today-pill">วันนี้</span>' if day.get('is_today') else ''}
                </div>
                <div class="cell-center">
                    {main_badge}
                </div>
                <div class="cell-bottom">
                    {support_d_html}
                    {support_b_html}
                </div>
            </div>
            """

    # Workload stats badges
    stats_items_html = ""
    for mem, count in stats.items():
        stats_items_html += f"""
        <div class="member-stat-card">
            <div class="stat-name">{mem}</div>
            <div class="stat-details">
                <span class="d-count">D เช้า: <strong>{count['d_day']}</strong></span>
                <span class="b-count">B ดึก: <strong>{count['b_night']}</strong></span>
                <span class="total-count">รวม: <strong>{count['total']}</strong> กะ</span>
            </div>
        </div>
        """

    # Separate Month and Year options
    months_options_html = "".join([
        f'<option value="{i}" {"selected" if i == m else ""}>{THAI_MONTHS[i]}</option>'
        for i in range(1, 13)
    ])

    available_years = [2026, 2027, 2028, 2029]
    years_options_html = "".join([
        f'<option value="{yr}" {"selected" if yr == y else ""}>พ.ศ. {yr + 543} ({yr})</option>'
        for yr in available_years
    ])

    # Member rows for modal with replace/delete buttons
    member_rows_html = "".join([
        f"""
        <div class="member-row-item">
            <span class="member-tag-badge">{name}</span>
            <div class="member-btn-group">
                <button class="btn-sm btn-replace" onclick="promptReplace('{name}')">✏️ เปลี่ยนชื่อ/แทนที่ทุกจุด</button>
                <button class="btn-sm btn-del" onclick="promptRemove('{name}')" title="ลบชื่อ">&times;</button>
            </div>
        </div>
        """
        for name in members
    ])

    member_swap_opts = "".join([
        f'<option value="{name}">{name}</option>' for name in members
    ])

    replace_who_opts = "".join([
        f'<option value="{name}">แทนที่ตำแหน่งของ {name} ทุกจุด</option>' for name in members
    ])

    html = f"""
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{data['thai_title']}</title>
        <script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
        <style>
            * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
            body {{ background: #F8FAFC; margin: 0; padding: 20px; color: #1E293B; }}
            .app-container {{ max-width: 1250px; margin: 0 auto; background: #FFFFFF; border-radius: 20px; box-shadow: 0 4px 25px rgba(0,0,0,0.06); padding: 24px; }}
            
            /* Top Navigation Bar */
            .nav-tabs {{ display: flex; gap: 8px; margin-bottom: 20px; border-bottom: 2px solid #E2E8F0; padding-bottom: 12px; }}
            .tab-link {{ text-decoration: none; padding: 8px 18px; border-radius: 10px; font-weight: 600; font-size: 14px; color: #64748B; transition: all 0.2s; }}
            .tab-link:hover {{ background: #F1F5F9; color: #0F172A; }}
            .tab-link.active {{ background: #1E3A8A; color: #FFFFFF; box-shadow: 0 2px 8px rgba(30,58,138,0.25); }}

            /* Header Section */
            .calendar-header {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px; margin-bottom: 18px; }}
            .title-area h1 {{ margin: 0; font-size: 24px; color: #0F172A; display: flex; align-items: center; gap: 8px; }}
            .title-area .subtitle {{ font-size: 13px; color: #64748B; margin-top: 4px; }}
            
            /* Month Navigation & Controls */
            .controls-area {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
            .month-select {{ padding: 8px 14px; border-radius: 10px; border: 1px solid #CBD5E1; font-size: 14px; font-weight: 600; background: #F8FAFC; color: #1E293B; cursor: pointer; }}
            .nav-btn {{ text-decoration: none; padding: 8px 14px; background: #F1F5F9; color: #334155; border-radius: 8px; font-weight: 600; font-size: 13px; transition: background 0.15s; }}
            .nav-btn:hover {{ background: #E2E8F0; }}
            .btn-action {{ padding: 8px 14px; background: #3B82F6; color: #FFFFFF; border: none; border-radius: 8px; font-weight: 600; font-size: 13px; cursor: pointer; transition: background 0.2s; display: inline-flex; align-items: center; gap: 5px; }}
            .btn-action:hover {{ background: #2563EB; }}
            .btn-secondary {{ background: #E2E8F0; color: #334155; }}
            .btn-secondary:hover {{ background: #CBD5E1; }}
            .btn-save-img {{ background: #059669; }}
            .btn-save-img:hover {{ background: #047857; }}
            .btn-save-img:disabled {{ opacity: 0.65; cursor: wait; }}
            .export-header {{ display: none; margin-bottom: 16px; border-bottom: 2px solid #E2E8F0; padding-bottom: 12px; }}
            .export-header h2 {{ margin: 0; font-size: 22px; color: #1E3A8A; }}
            .export-header .export-sub {{ font-size: 13px; color: #64748B; margin-top: 4px; }}
            .select-static-val {{ flex: 1; text-align: center; font-size: 12px; font-weight: 700; background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; padding: 2px 4px; line-height: 1.4; }}

            /* Workload Stats Bar */
            .stats-section {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 14px 18px; margin-bottom: 20px; }}
            .stats-title {{ font-size: 13px; font-weight: 700; color: #475569; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }}
            .stats-grid {{ display: flex; gap: 12px; flex-wrap: wrap; }}
            .member-stat-card {{ background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 10px; padding: 8px 14px; display: flex; align-items: center; gap: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.03); }}
            .stat-name {{ font-weight: 700; font-size: 14px; color: #1E3A8A; }}
            .stat-details {{ display: flex; gap: 8px; font-size: 12px; color: #64748B; }}
            .d-count strong {{ color: #2563EB; }}
            .b-count strong {{ color: #059669; }}
            .total-count strong {{ color: #D97706; }}

            /* 7-Day Grid Calendar */
            .calendar-grid-wrapper {{ overflow-x: auto; }}
            .weekdays-header {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 8px; min-width: 880px; margin-bottom: 8px; }}
            .weekday-col {{ text-align: center; font-weight: 700; font-size: 14px; padding: 10px 0; border-radius: 8px; background: #F1F5F9; color: #334155; }}
            .weekday-col.sun {{ color: #DC2626; background: #FEE2E2; }}
            .weekday-col.sat {{ color: #7C3AED; background: #EDE9FE; }}

            .days-grid {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 8px; min-width: 880px; }}
            .day-cell {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 10px; min-height: 125px; display: flex; flex-direction: column; justify-content: space-between; position: relative; transition: all 0.15s; }}
            .day-cell:hover {{ border-color: #94A3B8; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }}
            .day-cell.today {{ border: 2px solid #2563EB; background: #F0F7FF; }}
            .day-cell.other-month {{ background: #FAFAFA; border: 1px dashed #CBD5E1; opacity: 0.65; }}

            .cell-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }}
            .day-number {{ font-weight: 700; font-size: 16px; color: #0F172A; }}
            .today-pill {{ background: #2563EB; color: #FFFFFF; font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 8px; }}

            /* Main Shift Badges */
            .cell-center {{ text-align: center; margin: 4px 0; }}
            .shift-badge {{ border-radius: 8px; padding: 4px 6px; }}
            .day-shift {{ background: #FEF3C7; border: 1px solid #FDE68A; color: #92400E; }}
            .night-shift {{ background: #E0E7FF; border: 1px solid #C7D2FE; color: #3730A3; }}
            .shift-title {{ font-size: 13px; font-weight: 700; }}
            .shift-sub {{ font-size: 10px; }}
            .off-label {{ color: #DC2626; font-weight: 700; font-size: 14px; margin: 2px 0; }}

            /* Dropdowns for Support Slots (Fixed 2-row alignment) */
            .cell-bottom {{ display: flex; flex-direction: column; gap: 4px; margin-top: auto; }}
            .support-slot {{ display: flex; align-items: center; gap: 4px; border-radius: 6px; padding: 2px 6px; height: 32px; box-sizing: border-box; }}
            .slot-d {{ background: #EFF6FF; border: 1px solid #BFDBFE; }}
            .slot-b {{ background: #ECFDF5; border: 1px solid #A7F3D0; }}
            .slot-placeholder {{ visibility: hidden; pointer-events: none; height: 32px; }}
            .slot-tag {{ font-size: 11px; font-weight: 700; white-space: nowrap; min-width: 42px; }}
            .d-tag {{ color: #1D4ED8; }}
            .b-tag {{ color: #047857; }}

            .member-select {{ width: 100%; border: 1px solid #CBD5E1; border-radius: 6px; padding: 2px 4px; font-size: 12px; font-weight: 700; background: #FFFFFF; cursor: pointer; }}
            .select-d {{ color: #1E40AF; }}
            .select-b {{ color: #065F46; }}
            .member-select:focus {{ outline: 2px solid #3B82F6; }}

            /* Toast Notification */
            #toast {{ visibility: hidden; min-width: 200px; background-color: #0F172A; color: #fff; text-align: center; border-radius: 10px; padding: 12px 18px; position: fixed; z-index: 1000; bottom: 30px; right: 30px; font-size: 14px; font-weight: 600; box-shadow: 0 4px 15px rgba(0,0,0,0.2); transition: visibility 0.2s, opacity 0.2s; opacity: 0; }}
            #toast.show {{ visibility: visible; opacity: 1; }}

            /* Member Management Modal & Actions */
            .modal-backdrop {{ display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(15,23,42,0.55); z-index: 999; justify-content: center; align-items: center; }}
            .modal-content {{ background: #FFFFFF; border-radius: 18px; padding: 24px; width: 92%; max-width: 540px; box-shadow: 0 10px 30px rgba(0,0,0,0.15); max-height: 90vh; overflow-y: auto; }}
            .modal-header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; border-bottom: 1px solid #E2E8F0; padding-bottom: 12px; }}
            .modal-title {{ font-size: 18px; font-weight: 700; color: #0F172A; margin: 0; }}
            .close-modal {{ background: none; border: none; font-size: 24px; cursor: pointer; color: #64748B; padding: 0; line-height: 1; }}

            .modal-section {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px; padding: 14px 16px; margin-bottom: 14px; }}
            .section-title {{ font-size: 13px; font-weight: 700; color: #1E293B; margin-bottom: 10px; }}

            .member-row-item {{ display: flex; justify-content: space-between; align-items: center; background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 8px; padding: 6px 12px; margin-bottom: 6px; }}
            .member-tag-badge {{ font-weight: 700; font-size: 14px; color: #1E3A8A; }}
            .member-btn-group {{ display: flex; gap: 6px; align-items: center; }}

            .btn-sm {{ padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer; border: none; transition: background 0.15s; }}
            .btn-replace {{ background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }}
            .btn-replace:hover {{ background: #DBEAFE; }}
            .btn-del {{ background: #FEE2E2; color: #DC2626; border: 1px solid #FECACA; font-weight: 700; font-size: 13px; }}
            .btn-del:hover {{ background: #FCA5A5; color: #FFFFFF; }}

            .swap-section {{ background: #FFFBEB; border-color: #FDE68A; }}
            .swap-controls {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }}
            .swap-select {{ flex: 1; padding: 7px 10px; border-radius: 8px; border: 1px solid #CBD5E1; font-weight: 600; font-size: 13px; background: #FFFFFF; color: #1E293B; min-width: 90px; }}
            .btn-swap {{ background: #D97706; }}
            .btn-swap:hover {{ background: #B45309; }}
        </style>
    </head>
    <body>
        <div class="app-container">
            <!-- Navigation Tabs -->
            <div class="nav-tabs">
                <a href="/calendar?year={y}&month={m}" class="tab-link">🗓️ ปฏิทินกะรวม (All Shifts)</a>
                <a href="/support-calendar?year={y}&month={m}" class="tab-link active">👥 ตารางเสริมกะ ทีม {team} (Support Shifts)</a>
            </div>

            <!-- Header -->
            <div class="calendar-header">
                <div class="title-area">
                    <h1>👥 ตารางเสริมกะ ทีม {team}</h1>
                    <div class="subtitle">คนของทีม A เข้าเสริม <strong>กะ D เช้า (08:00 - 20:00)</strong> และ <strong>กะ B ดึก (20:00 - 08:00)</strong> ในวันหยุด</div>
                </div>
                <div class="controls-area">
                    <select id="monthSelect" class="month-select" onchange="onDateChange()">
                        {months_options_html}
                    </select>
                    <select id="yearSelect" class="month-select" onchange="onDateChange()">
                        {years_options_html}
                    </select>
                    <a href="/support-calendar?year={prev_y}&month={prev_m}" class="nav-btn">◀ ก่อนหน้า</a>
                    <a href="/support-calendar?year={date.today().year}&month={date.today().month}" class="nav-btn">เดือนนี้</a>
                    <a href="/support-calendar?year={next_y}&month={next_m}" class="nav-btn">ถัดไป ▶</a>
                    <button class="btn-action" onclick="openMemberModal()">⚙️ จัดการรายชื่อ</button>
                    <button class="btn-action btn-secondary" onclick="resetToAutoRotation()">🔄 คืนค่ารอบอัตโนมัติ</button>
                    <button id="btnSaveImg" class="btn-action btn-save-img" onclick="saveCalendarImage()">📸 บันทึกรูปภาพ</button>
                </div>
            </div>

            <div id="calendarExportArea">
                <div class="export-header">
                    <h2>👥 {data['thai_title']}</h2>
                    <div class="export-sub">คนของทีม {team} เข้าเสริม กะ D เช้า (08:00 - 20:00 น.) และ กะ B ดึก (20:00 - 08:00 น.) ในวันหยุด</div>
                </div>

                <!-- Workload Stats -->
                <div class="stats-section">
                    <div class="stats-title">
                        <span>📊 สรุปจำนวนกะที่เข้าเสริมในเดือนนี้ (Workload Distribution):</span>
                        <span class="stats-hint" style="font-size: 11px; color: #64748B; font-weight: normal;">*เปลี่ยนชื่อในดรอปดาว ระบบจะบันทึกและคำนวณอัตโนมัติ</span>
                    </div>
                    <div class="stats-grid">
                        {stats_items_html}
                    </div>
                </div>

                <!-- Calendar Grid -->
                <div class="calendar-grid-wrapper">
                    <div class="weekdays-header">
                        <div class="weekday-col sun">อาทิตย์</div>
                        <div class="weekday-col">จันทร์</div>
                        <div class="weekday-col">อังคาร</div>
                        <div class="weekday-col">พุธ</div>
                        <div class="weekday-col">พฤหัสบดี</div>
                        <div class="weekday-col">ศุกร์</div>
                        <div class="weekday-col sat">เสาร์</div>
                    </div>
                    <div class="days-grid">
                        {cells_html}
                    </div>
                </div>
            </div>
        </div>

        <!-- Toast Notification -->
        <div id="toast">บันทึกเรียบร้อยแล้ว ✅</div>

        <!-- Member Management Modal -->
        <div class="modal-backdrop" id="memberModal">
            <div class="modal-content">
                <div class="modal-header">
                    <div>
                        <h3 class="modal-title">⚙️ จัดการรายชื่อ & สลับตำแหน่งเสริมกะ</h3>
                        <div style="font-size: 12px; color: #64748B; margin-top: 2px;">เปลี่ยนชื่อ สลับตำแหน่ง หรือแทนที่คนทุกจุดบนปฏิทินในคลิกเดียว</div>
                    </div>
                    <button class="close-modal" onclick="closeMemberModal()">&times;</button>
                </div>

                <!-- Section 1: Current Members with Rename/Replace -->
                <div class="modal-section">
                    <div class="section-title">👥 รายชื่อปัจจุบัน (กด "เปลี่ยนชื่อ" เพื่อแทนที่ทุกจุดทันที):</div>
                    <div class="member-list">
                        {member_rows_html}
                    </div>
                </div>

                <!-- Section 2: Swap Members in 1 Click -->
                <div class="modal-section swap-section">
                    <div class="section-title">🔄 สลับตำแหน่งงานทั้งหมด (Swap Roles Everywhere):</div>
                    <div style="font-size: 11px; color: #78350F; margin-bottom: 8px;">สลับหน้าที่ระหว่าง 2 คนนี้ทุกจุดบนปฏิทินพร้อมกันในคลิกเดียว</div>
                    <div class="swap-controls">
                        <select id="swapA" class="swap-select">
                            {member_swap_opts}
                        </select>
                        <span style="font-weight: 700; color: #B45309;">⇄</span>
                        <select id="swapB" class="swap-select">
                            {member_swap_opts}
                        </select>
                        <button class="btn-action btn-swap" onclick="executeSwap()">สลับตำแหน่งกันทันที</button>
                    </div>
                </div>

                <!-- Section 3: Add New Member (with optional replacement) -->
                <div class="modal-section">
                    <div class="section-title">➕ เพิ่มรายชื่อใหม่:</div>
                    <div style="display: flex; flex-direction: column; gap: 8px;">
                        <input type="text" id="newMemberInput" placeholder="พิมพ์ชื่อใหม่ (เช่น KENG หรือ โก๋)" style="padding: 8px 12px; border: 1px solid #CBD5E1; border-radius: 8px; font-size: 14px;">
                        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
                            <select id="replaceTarget" style="flex: 1; min-width: 180px; padding: 7px 10px; border: 1px solid #CBD5E1; border-radius: 8px; font-size: 12px;">
                                <option value="">- เพิ่มเป็นคนใหม่ (ไม่แทนที่ใคร) -</option>
                                {replace_who_opts}
                            </select>
                            <button class="btn-action" onclick="addNewMember()">+ เพิ่ม/แทนที่</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            function onDateChange() {{
                const m = document.getElementById("monthSelect").value;
                const y = document.getElementById("yearSelect").value;
                window.location.href = "/support-calendar?year=" + y + "&month=" + m;
            }}

            function showToast(msg) {{
                const toast = document.getElementById("toast");
                toast.innerText = msg;
                toast.className = "show";
                setTimeout(() => {{ toast.className = toast.className.replace("show", ""); }}, 2000);
            }}

            async function saveAssignment(dateStr, slot, member) {{
                try {{
                    const res = await fetch("/api/support-shifts/assign", {{
                        method: "POST",
                        headers: {{ "Content-Type": "application/json" }},
                        body: JSON.stringify({{ date: dateStr, slot: slot, member: member }})
                    }});
                    const data = await res.json();
                    if (data.status === "ok") {{
                        showToast(`บันทึก ${{member || "ว่าง"}} วันที่ ${{dateStr}} แล้ว ✅`);
                    }}
                }} catch (e) {{
                    console.error(e);
                    showToast("เกิดข้อผิดพลาดในการบันทึก ❌");
                }}
            }}

            async function resetToAutoRotation() {{
                if (!confirm("ต้องการรีเซ็ตตารางเดือนนี้กลับเป็นรอบอัตโนมัติใช่หรือไม่?")) return;
                try {{
                    const res = await fetch("/api/support-shifts/reset-month", {{
                        method: "POST",
                        headers: {{ "Content-Type": "application/json" }},
                        body: JSON.stringify({{ year: {y}, month: {m} }})
                    }});
                    window.location.reload();
                }} catch (e) {{
                    alert("เกิดข้อผิดพลาด");
                }}
            }}

            function openMemberModal() {{
                document.getElementById("memberModal").style.display = "flex";
            }}

            function closeMemberModal() {{
                document.getElementById("memberModal").style.display = "none";
                window.location.reload();
            }}

            async function promptReplace(oldName) {{
                const newName = prompt(`ต้องการเปลี่ยนชื่อ "${{oldName}}" เป็นชื่อใด?\\n(ระบบจะเปลี่ยนชื่อและแทนที่ตำแหน่งของ ${{oldName}} ทุกจุดบนปฏิทินทันที):`);
                if (!newName || !newName.trim()) return;
                const cleanName = newName.trim().toUpperCase();
                if (cleanName === oldName) return;

                try {{
                    const res = await fetch("/api/support-shifts/replace", {{
                        method: "POST",
                        headers: {{ "Content-Type": "application/json" }},
                        body: JSON.stringify({{ old_member: oldName, new_member: cleanName }})
                    }});
                    const data = await res.json();
                    if (data.status === "ok") {{
                        alert(`เปลี่ยน "${{oldName}}" เป็น "${{cleanName}}" แทนที่ทุกจุดเรียบร้อยแล้ว ✅`);
                        window.location.reload();
                    }}
                }} catch (e) {{
                    alert("เกิดข้อผิดพลาดในการเปลี่ยนชื่อ");
                }}
            }}

            async function promptRemove(name) {{
                const doDelete = confirm(`ต้องการลบ "${{name}}" ใช่หรือไม่?\\n\\n- กด [OK] เพื่อยืนยันการลบชื่อออก\\n(หากต้องการเอาคนใหม่มาแทนที่ตำแหน่งเดิม แนะนำให้กดปุ่ม '✏️ เปลี่ยนชื่อ/แทนที่ทุกจุด' แทนครับ)`);
                if (!doDelete) return;

                try {{
                    const res = await fetch("/api/support-shifts/remove", {{
                        method: "POST",
                        headers: {{ "Content-Type": "application/json" }},
                        body: JSON.stringify({{ member: name }})
                    }});
                    const data = await res.json();
                    if (data.status === "ok") {{
                        window.location.reload();
                    }}
                }} catch (e) {{
                    alert("เกิดข้อผิดพลาดในการลบชื่อ");
                }}
            }}

            async function executeSwap() {{
                const a = document.getElementById("swapA").value;
                const b = document.getElementById("swapB").value;
                if (!a || !b) {{
                    alert("กรุณาเลือกรายชื่อให้ครบทั้ง 2 คน");
                    return;
                }}
                if (a === b) {{
                    alert("กรุณาเลือก 2 คนที่ต่างกันเพื่อสลับตำแหน่ง");
                    return;
                }}
                if (!confirm(`ยืนยันการสลับหน้าที่ทุกจุดระหว่าง "${{a}}" กับ "${{b}}" หรือไม่?`)) return;

                try {{
                    const res = await fetch("/api/support-shifts/swap", {{
                        method: "POST",
                        headers: {{ "Content-Type": "application/json" }},
                        body: JSON.stringify({{ member_a: a, member_b: b }})
                    }});
                    const data = await res.json();
                    if (data.status === "ok") {{
                        alert(`สลับตำแหน่งงานระหว่าง "${{a}}" และ "${{b}}" ทุกจุดเรียบร้อยแล้ว ✅`);
                        window.location.reload();
                    }}
                }} catch (e) {{
                    alert("เกิดข้อผิดพลาดในการสลับตำแหน่ง");
                }}
            }}

            async function addNewMember() {{
                const input = document.getElementById("newMemberInput");
                const name = input.value.trim().toUpperCase();
                if (!name) {{
                    alert("กรุณากรอกชื่อ");
                    return;
                }}
                const replaceWho = document.getElementById("replaceTarget").value;

                if (replaceWho) {{
                    if (!confirm(`ยืนยันการนำ "${{name}}" มาแทนที่ตำแหน่งของ "${{replaceWho}}" ทุกจุดบนปฏิทิน?`)) return;
                    try {{
                        const res = await fetch("/api/support-shifts/replace", {{
                            method: "POST",
                            headers: {{ "Content-Type": "application/json" }},
                            body: JSON.stringify({{ old_member: replaceWho, new_member: name }})
                        }});
                        window.location.reload();
                    }} catch (e) {{
                        alert("เกิดข้อผิดพลาดในการแทนที่");
                    }}
                }} else {{
                    try {{
                        const res = await fetch("/api/support-shifts/members", {{
                            method: "POST",
                            headers: {{ "Content-Type": "application/json" }},
                            body: JSON.stringify({{ members: [...currentMembers, name] }})
                        }});
                        window.location.reload();
                    }} catch (e) {{
                        alert("เกิดข้อผิดพลาด");
                    }}
                }}
            }}

            let currentMembers = {json.dumps(members)};

            async function saveCalendarImage() {{
                const btn = document.getElementById("btnSaveImg");
                const area = document.getElementById("calendarExportArea");
                if (typeof html2canvas === "undefined") {{
                    alert("ไม่สามารถโหลดตัวสร้างรูปภาพได้ กรุณาตรวจสอบการเชื่อมต่ออินเทอร์เน็ต");
                    return;
                }}
                const origText = btn.innerText;
                btn.disabled = true;
                btn.innerText = "⏳ กำลังสร้างรูป...";

                // Snapshot current dropdown values from live DOM
                const liveSelects = Array.from(area.querySelectorAll("select.member-select"));
                const selectedTexts = liveSelects.map(s => s.value || "-");

                try {{
                    const targetW = 1500;
                    const targetH = 1000; // Exact 3:2 aspect ratio (output 3000x2000 at scale 2)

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

                            const appContainer = clonedDoc.querySelector(".app-container");
                            if (appContainer) {{
                                appContainer.style.maxWidth = "none";
                                appContainer.style.width = targetW + "px";
                                appContainer.style.padding = "0";
                                appContainer.style.margin = "0";
                                appContainer.style.boxShadow = "none";
                                appContainer.style.borderRadius = "0";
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

                            const statsSec = clonedArea.querySelector(".stats-section");
                            if (statsSec) {{
                                statsSec.style.padding = "10px 14px";
                                statsSec.style.marginBottom = "12px";
                            }}

                            const hint = clonedArea.querySelector(".stats-hint");
                            if (hint) hint.style.display = "none";

                            const wrapper = clonedArea.querySelector(".calendar-grid-wrapper");
                            if (wrapper) {{
                                wrapper.style.overflow = "visible";
                                wrapper.style.flex = "1";
                                wrapper.style.display = "flex";
                                wrapper.style.flexDirection = "column";
                            }}

                            const wHeader = clonedArea.querySelector(".weekdays-header");
                            if (wHeader) {{
                                wHeader.style.minWidth = "0";
                                wHeader.style.width = "100%";
                                wHeader.style.marginBottom = "6px";
                            }}

                            const daysGrid = clonedArea.querySelector(".days-grid");
                            if (daysGrid) {{
                                daysGrid.style.minWidth = "0";
                                daysGrid.style.width = "100%";
                                daysGrid.style.flex = "1";
                                daysGrid.style.gridAutoRows = "1fr";
                                daysGrid.style.gap = "6px";
                            }}

                            clonedArea.querySelectorAll(".day-cell").forEach(cell => {{
                                cell.style.minHeight = "0";
                                cell.style.height = "100%";
                                cell.style.padding = "7px 8px";
                            }});

                            clonedArea.querySelectorAll(".support-slot").forEach(slot => {{
                                slot.style.height = "26px";
                                slot.style.padding = "1px 5px";
                            }});

                            // Replace <select> with crisp static badge for clean PNG rendering
                            const clonedSelects = clonedArea.querySelectorAll("select.member-select");
                            clonedSelects.forEach((sel, idx) => {{
                                const span = clonedDoc.createElement("span");
                                span.className = "select-static-val";
                                span.style.color = sel.classList.contains("select-d") ? "#1E40AF" : "#065F46";
                                span.style.padding = "1px 4px";
                                span.style.fontSize = "12px";
                                span.textContent = selectedTexts[idx] || "-";
                                sel.parentNode.replaceChild(span, sel);
                            }});
                        }}
                    }});

                    const link = document.createElement("a");
                    link.download = "ตารางเสริมกะ_ทีม{team}_{data['month_name']}_{data['be_year']}.png";
                    link.href = canvas.toDataURL("image/png");
                    link.click();
                    showToast("บันทึกรูปภาพเต็มกรอบ 3:2 เรียบร้อยแล้ว 📸");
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
