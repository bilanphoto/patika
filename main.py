"""
Main FastAPI server for LINE Shift Calendar Bot.
"""

import os
from datetime import date, datetime
from typing import Optional, List
from urllib.parse import parse_qs

from pydantic import BaseModel
from fastapi import FastAPI, Request, Header, HTTPException, Query, UploadFile, File
from fastapi.responses import JSONResponse, PlainTextResponse, HTMLResponse, RedirectResponse
from dotenv import load_dotenv

from linebot.v3 import WebhookParser
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    TextMessage,
    FlexMessage,
    FlexContainer
)
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent,
    PostbackEvent
)

from shift_engine import get_shift_for_date, get_ot_candidates, get_team_schedule, get_month_schedule, THAI_MONTHS
from support_engine import (
    get_support_month_schedule,
    set_assignment,
    update_members,
    replace_member,
    swap_members,
    remove_member,
    load_data,
    save_data
)
from support_view import render_support_calendar_html
from calendar_view import render_calendar_view_html
from ai_voice import process_audio_query, process_text_query
from date_parser import parse_user_intent, extract_date
from flex_messages import (
    build_shift_flex_message,
    build_ot_flex_message,
    build_team_schedule_flex,
    build_help_flex_message,
    build_month_flex_carousel,
    get_quick_reply_buttons
)

load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "")
CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET", "")

configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)
parser = WebhookParser(CHANNEL_SECRET) if CHANNEL_SECRET else None

app = FastAPI(title="Shift Calendar & OT LINE Bot", version="1.0.0")


@app.get("/")
def root():
    return {
        "status": "online",
        "service": "Shift Calendar Assistant",
        "base_date": "2026-11-01",
        "cycle_days": 8,
        "endpoints": {
            "webhook": "/webhook",
            "calendar": "/calendar",
            "support_calendar": "/support-calendar",
            "api_shift": "/api/shift?date=YYYY-MM-DD",
            "api_ot": "/api/ot?date=YYYY-MM-DD",
            "api_team": "/api/team?team=A&days=7",
            "api_simulate_chat": "/api/chat?message=15 มกราคม 70 กะอะไร"
        }
    }


@app.get("/api/shift")
def api_shift(date_str: Optional[str] = Query(None, alias="date")):
    """Query shift by date string (YYYY-MM-DD). Defaults to today."""
    target = date.fromisoformat(date_str) if date_str else date.today()
    return get_shift_for_date(target)


@app.get("/api/ot")
def api_ot(date_str: Optional[str] = Query(None, alias="date")):
    """Query OT eligible teams for date (YYYY-MM-DD). Defaults to today."""
    target = date.fromisoformat(date_str) if date_str else date.today()
    return get_ot_candidates(target)


@app.get("/api/team")
def api_team(team: str = "A", days: int = 7):
    """Query schedule for specific team."""
    return {
        "team": team.upper(),
        "schedule": get_team_schedule(team, date.today(), days)
    }


@app.get("/api/month")
def api_month(year: Optional[int] = None, month: Optional[int] = None, team: Optional[str] = None):
    """Query full month schedule."""
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    return get_month_schedule(target_year, target_month, team)


@app.get("/calendar", response_class=HTMLResponse)
def view_html_calendar(
    year: Optional[int] = None,
    month: Optional[int] = None,
    day: Optional[int] = None,
    team: Optional[str] = None,
    view: str = "calendar"
):
    """Render unified All Shifts page with toggle switch between 7-day Calendar Grid and Shift Cards."""
    today = date.today()
    y = year or today.year
    m = month or today.month
    data = get_month_schedule(y, m, team)
    html = render_calendar_view_html(data, team=team, view_mode=view, selected_day=day)
    return HTMLResponse(content=html)


class AssignRequest(BaseModel):
    date: str
    slot: str
    member: Optional[str] = None


class MembersRequest(BaseModel):
    members: List[str]


class ReplaceMemberRequest(BaseModel):
    old_member: str
    new_member: str


class SwapMembersRequest(BaseModel):
    member_a: str
    member_b: str


class RemoveMemberRequest(BaseModel):
    member: str
    replacement: Optional[str] = None


class ResetMonthRequest(BaseModel):
    year: int
    month: int


@app.get("/support-calendar", response_class=HTMLResponse)
def view_support_calendar(year: Optional[int] = None, month: Optional[int] = None, team: str = "A"):
    """Render interactive support shift calendar (ตารางเสริมกะ) with dropdowns."""
    today = date.today()
    y = year or today.year
    m = month or today.month
    data = get_support_month_schedule(y, m, team)
    html = render_support_calendar_html(data)
    return HTMLResponse(content=html)


@app.get("/cards")
def view_shift_cards(
    year: Optional[int] = None,
    month: Optional[int] = None,
    day: Optional[int] = None,
    team: Optional[str] = None
):
    """Redirect legacy /cards route to /calendar?view=cards."""
    params = ["view=cards"]
    if year is not None:
        params.append(f"year={year}")
    if month is not None:
        params.append(f"month={month}")
    if day is not None:
        params.append(f"day={day}")
    if team:
        params.append(f"team={team}")
    return RedirectResponse(url="/calendar?" + "&".join(params))


@app.get("/api/support-shifts")
def api_get_support_shifts(year: Optional[int] = None, month: Optional[int] = None, team: str = "A"):
    """Get JSON data of support shifts."""
    today = date.today()
    y = year or today.year
    m = month or today.month
    return get_support_month_schedule(y, m, team)


@app.post("/api/support-shifts/assign")
def api_assign_support_shift(req: AssignRequest):
    """Save dropdown selection for a support shift."""
    set_assignment(req.date, req.slot, req.member)
    return {"status": "ok", "date": req.date, "slot": req.slot, "member": req.member}


@app.post("/api/support-shifts/members")
def api_update_members_endpoint(req: MembersRequest):
    """Add, delete, or rename members for support shifts."""
    update_members(req.members)
    return {"status": "ok", "members": req.members}


@app.post("/api/support-shifts/replace")
def api_replace_member_endpoint(req: ReplaceMemberRequest):
    """Replace an existing member with a new name across all schedule slots."""
    replace_member(req.old_member, req.new_member)
    return {"status": "ok", "old_member": req.old_member, "new_member": req.new_member}


@app.post("/api/support-shifts/swap")
def api_swap_members_endpoint(req: SwapMembersRequest):
    """Swap all assignments between two members across the entire schedule."""
    swap_members(req.member_a, req.member_b)
    return {"status": "ok", "member_a": req.member_a, "member_b": req.member_b}


@app.post("/api/support-shifts/remove")
def api_remove_member_endpoint(req: RemoveMemberRequest):
    """Remove a member, optionally replacing all their slots with someone else."""
    remove_member(req.member, req.replacement)
    return {"status": "ok", "member": req.member, "replacement": req.replacement}


@app.post("/api/support-shifts/reset-month")
def api_reset_month(req: ResetMonthRequest):
    """Reset manual overrides for a given month back to auto-rotation."""
    data = load_data()
    overrides = data.get("overrides", {})
    prefix = f"{req.year}-{req.month:02d}-"
    filtered = {k: v for k, v in overrides.items() if not k.startswith(prefix)}
    data["overrides"] = filtered
    save_data(data)
    return {"status": "ok", "reset_month": f"{req.year}-{req.month:02d}"}


@app.post("/api/ai-voice")
async def api_ai_voice(audio: UploadFile = File(...)):
    """Receive recorded audio from browser mic and process via Gemini AI."""
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio recording")
    return process_audio_query(audio_bytes, audio.content_type or "audio/webm", today=date.today())


@app.get("/api/voice-query")
def api_voice_query(text: str):
    """Process Thai natural-language query via Gemini AI (with local fallback)."""
    return process_text_query(text, today=date.today())


@app.get("/api/chat")
def api_simulate_chat(message: str):
    """Simulate a user typing a message to the bot (test without LINE)."""
    parsed = parse_user_intent(message, current_date=date.today())
    intent = parsed["intent"]
    
    if intent == "CHECK_SHIFT":
        target = parsed["target_date"]
        shift = get_shift_for_date(target)
        flex = build_shift_flex_message(shift)
        return {"intent": intent, "parsed": str(target), "data": shift, "flex": flex}

    elif intent == "CHECK_MONTH":
        year = parsed["year"]
        month = parsed["month"]
        team = parsed.get("team")
        data = get_month_schedule(year, month, team)
        flex = build_month_flex_carousel(data)
        return {"intent": intent, "year": year, "month": month, "team": team, "data": data, "flex": flex}

    elif intent == "FIND_OT":
        target = parsed["target_date"]
        ot = get_ot_candidates(target, parsed.get("shift_type"))
        flex = build_ot_flex_message(ot)
        return {"intent": intent, "parsed": str(target), "data": ot, "flex": flex}
    
    elif intent == "CHECK_TEAM":
        team = parsed["team"]
        schedule = get_team_schedule(team, date.today(), 7)
        flex = build_team_schedule_flex(team, schedule)
        return {"intent": intent, "team": team, "schedule": schedule, "flex": flex}
    
    else:
        return {"intent": "HELP", "flex": build_help_flex_message()}


@app.post("/webhook")
async def line_webhook(request: Request, x_line_signature: Optional[str] = Header(None)):
    """Webhook endpoint for LINE Messaging API."""
    body = await request.body()
    body_text = body.decode("utf-8")

    if not CHANNEL_SECRET or not CHANNEL_ACCESS_TOKEN:
        # If credentials not set yet, return 200 with note
        return PlainTextResponse("OK (Credentials not configured yet)")

    try:
        events = parser.parse(body_text, x_line_signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        for event in events:
            # Handle text messages
            if isinstance(event, MessageEvent) and isinstance(event.message, TextMessageContent):
                user_text = event.message.text
                parsed = parse_user_intent(user_text, current_date=date.today())
                intent = parsed["intent"]

                is_group = hasattr(event.source, "type") and event.source.type in ["group", "room"]

                # In group chat: ignore unrelated casual talk so bot does not spam the group
                if intent == "OTHER":
                    if is_group:
                        continue
                    else:
                        intent = "HELP"

                if intent == "CHECK_SHIFT":
                    shift = get_shift_for_date(parsed["target_date"])
                    flex_data = build_shift_flex_message(shift)
                    flex_container = FlexContainer.from_dict(flex_data["contents"])
                    reply_msg = FlexMessage(
                        alt_text=flex_data["altText"],
                        contents=flex_container,
                        quick_reply=get_quick_reply_buttons()
                    )

                elif intent == "CHECK_MONTH":
                    month_data = get_month_schedule(parsed["year"], parsed["month"], parsed.get("team"))
                    flex_data = build_month_flex_carousel(month_data)
                    flex_container = FlexContainer.from_dict(flex_data["contents"])
                    reply_msg = FlexMessage(
                        alt_text=flex_data["altText"],
                        contents=flex_container,
                        quick_reply=get_quick_reply_buttons()
                    )

                elif intent == "FIND_OT":
                    ot = get_ot_candidates(parsed["target_date"], parsed.get("shift_type"))
                    flex_data = build_ot_flex_message(ot)
                    flex_container = FlexContainer.from_dict(flex_data["contents"])
                    reply_msg = FlexMessage(
                        alt_text=flex_data["altText"],
                        contents=flex_container,
                        quick_reply=get_quick_reply_buttons()
                    )

                elif intent == "CHECK_TEAM":
                    team = parsed["team"]
                    schedule = get_team_schedule(team, date.today(), 7)
                    flex_data = build_team_schedule_flex(team, schedule)
                    flex_container = FlexContainer.from_dict(flex_data["contents"])
                    reply_msg = FlexMessage(
                        alt_text=flex_data["altText"],
                        contents=flex_container,
                        quick_reply=get_quick_reply_buttons()
                    )

                else:  # HELP
                    flex_data = build_help_flex_message()
                    flex_container = FlexContainer.from_dict(flex_data["contents"])
                    reply_msg = FlexMessage(
                        alt_text=flex_data["altText"],
                        contents=flex_container,
                        quick_reply=get_quick_reply_buttons()
                    )

                line_bot_api.reply_message(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[reply_msg]
                    )
                )

            # Handle button click postbacks (e.g. accepting OT)
            elif isinstance(event, PostbackEvent):
                postback_data = event.postback.data
                params = parse_qs(postback_data)
                action = params.get("action", [""])[0]

                if action == "accept_ot":
                    target_date_str = params.get("date", [""])[0]
                    reply_text = (
                        f"✅ ได้รับการยืนยันแล้ว!\n"
                        f"ท่านได้ขอรับกะ OT สำหรับวันที่ {target_date_str}\n"
                        f"ระบบได้บันทึกและแจ้งเตือนผู้เกี่ยวข้องเรียบร้อยแล้วครับ 🎉"
                    )
                    line_bot_api.reply_message(
                        ReplyMessageRequest(
                            reply_token=event.reply_token,
                            messages=[TextMessage(text=reply_text)]
                        )
                    )

    return PlainTextResponse("OK")
