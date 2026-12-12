"""
LINE Flex Message and Quick Reply builders for Shift Calendar Bot.
"""

from typing import Dict, List, Any


def get_quick_reply_buttons() -> Dict[str, Any]:
    """Return Quick Reply buttons for convenient tapping in LINE chat."""
    return {
        "items": [
            {
                "type": "action",
                "action": {
                    "type": "message",
                    "label": "☀️ กะวันนี้",
                    "text": "กะวันนี้"
                }
            },
            {
                "type": "action",
                "action": {
                    "type": "message",
                    "label": "🌙 กะพรุ่งนี้",
                    "text": "กะพรุ่งนี้"
                }
            },
            {
                "type": "action",
                "action": {
                    "type": "message",
                    "label": "📅 15 ม.ค. 70",
                    "text": "15 มกราคม 70 กะอะไร"
                }
            },
            {
                "type": "action",
                "action": {
                    "type": "message",
                    "label": "📅 ตารางเดือนนี้",
                    "text": "ตารางเดือนนี้"
                }
            },
            {
                "type": "action",
                "action": {
                    "type": "message",
                    "label": "📢 หาคนทำ OT",
                    "text": "หาคนทำ OT วันนี้"
                }
            },
            {
                "type": "action",
                "action": {
                    "type": "message",
                    "label": "❓ วิธีใช้",
                    "text": "วิธีใช้"
                }
            }
        ]
    }


def build_shift_flex_message(shift: Dict[str, Any]) -> Dict[str, Any]:
    """Build a stylish LINE Flex Message Bubble for daily shift information."""
    day_code = shift["day_shift"]["code"]
    day_time = shift["day_shift"]["time"]
    night_code = shift["night_shift"]["code"]
    night_time = shift["night_shift"]["time"]
    off_str = ", ".join(f"ทีม {t}" for t in shift["off_teams"])

    bubble = {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#1E3A8A",
            "paddingAll": "18px",
            "contents": [
                {
                    "type": "text",
                    "text": "ตารางเวรกะ (Shift Calendar)",
                    "color": "#93C5FD",
                    "size": "xs",
                    "weight": "bold"
                },
                {
                    "type": "text",
                    "text": shift["thai_date"],
                    "color": "#FFFFFF",
                    "size": "lg",
                    "weight": "bold",
                    "margin": "sm",
                    "wrap": True
                }
            ]
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                # Day Shift
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": "#FEF3C7",
                    "cornerRadius": "md",
                    "paddingAll": "12px",
                    "contents": [
                        {
                            "type": "box",
                            "layout": "horizontal",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": "☀️ กะเช้า (Day Shift)",
                                    "weight": "bold",
                                    "color": "#92400E",
                                    "size": "sm",
                                    "flex": 4
                                },
                                {
                                    "type": "text",
                                    "text": day_code,
                                    "weight": "bold",
                                    "color": "#B45309",
                                    "size": "md",
                                    "align": "end",
                                    "flex": 3
                                }
                            ]
                        },
                        {
                            "type": "text",
                            "text": f"เวลา: {day_time}",
                            "color": "#78350F",
                            "size": "xs",
                            "margin": "xs"
                        }
                    ]
                },
                # Night Shift
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": "#E0E7FF",
                    "cornerRadius": "md",
                    "paddingAll": "12px",
                    "contents": [
                        {
                            "type": "box",
                            "layout": "horizontal",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": "🌙 กะดึก (Night Shift)",
                                    "weight": "bold",
                                    "color": "#3730A3",
                                    "size": "sm",
                                    "flex": 4
                                },
                                {
                                    "type": "text",
                                    "text": night_code,
                                    "weight": "bold",
                                    "color": "#4338CA",
                                    "size": "md",
                                    "align": "end",
                                    "flex": 3
                                }
                            ]
                        },
                        {
                            "type": "text",
                            "text": f"เวลา: {night_time}",
                            "color": "#312E81",
                            "size": "xs",
                            "margin": "xs"
                        }
                    ]
                },
                # Off / OT Candidate
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": "#D1FAE5",
                    "cornerRadius": "md",
                    "paddingAll": "12px",
                    "contents": [
                        {
                            "type": "text",
                            "text": "🏖️ วันหยุด (ว่างทำ OT):",
                            "weight": "bold",
                            "color": "#065F46",
                            "size": "sm"
                        },
                        {
                            "type": "text",
                            "text": off_str,
                            "weight": "bold",
                            "color": "#047857",
                            "size": "md",
                            "margin": "xs"
                        }
                    ]
                }
            ]
        },
        "footer": {
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {
                        "type": "message",
                        "label": "📢 หาคนทำ OT",
                        "text": f"หาคนทำ OT วันที่ {shift['date']}"
                    }
                }
            ]
        }
    }
    return {
        "type": "flex",
        "altText": f"ตารางกะ {shift['thai_date']}: เช้า {day_code} / ดึก {night_code}",
        "contents": bubble,
        "quickReply": get_quick_reply_buttons()
    }


def build_ot_flex_message(ot_info: Dict[str, Any]) -> Dict[str, Any]:
    """Build a LINE Flex Card for announcing OT opportunity."""
    date_str = ot_info["thai_date"]
    iso_date = ot_info["date"]
    avail = ", ".join(f"ทีม {t}" for t in ot_info["available_teams"])

    bubble = {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#DC2626",
            "paddingAll": "18px",
            "contents": [
                {
                    "type": "text",
                    "text": "📢 ประกาศหาคนทำ OT / หาคนแทน",
                    "color": "#FEE2E2",
                    "size": "xs",
                    "weight": "bold"
                },
                {
                    "type": "text",
                    "text": date_str,
                    "color": "#FFFFFF",
                    "size": "lg",
                    "weight": "bold",
                    "margin": "sm"
                }
            ]
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "สถานะกะในวันดังกล่าว:",
                    "size": "sm",
                    "color": "#6B7280",
                    "weight": "bold"
                },
                {
                    "type": "box",
                    "layout": "horizontal",
                    "contents": [
                        {"type": "text", "text": "☀️ กะเช้า:", "size": "xs", "color": "#9CA3AF", "flex": 2},
                        {"type": "text", "text": ot_info["day_shift"]["code"], "size": "xs", "weight": "bold", "color": "#111827", "flex": 4}
                    ]
                },
                {
                    "type": "box",
                    "layout": "horizontal",
                    "contents": [
                        {"type": "text", "text": "🌙 กะดึก:", "size": "xs", "color": "#9CA3AF", "flex": 2},
                        {"type": "text", "text": ot_info["night_shift"]["code"], "size": "xs", "weight": "bold", "color": "#111827", "flex": 4}
                    ]
                },
                {
                    "type": "separator",
                    "margin": "md"
                },
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": "#ECFDF5",
                    "cornerRadius": "md",
                    "paddingAll": "12px",
                    "contents": [
                        {
                            "type": "text",
                            "text": "🎯 ทีมที่มีสิทธิ์ทำ OT (วันหยุด):",
                            "size": "xs",
                            "color": "#065F46",
                            "weight": "bold"
                        },
                        {
                            "type": "text",
                            "text": avail,
                            "size": "md",
                            "weight": "bold",
                            "color": "#059669",
                            "margin": "xs"
                        }
                    ]
                }
            ]
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": "#059669",
                    "action": {
                        "type": "postback",
                        "label": "✋ ฉันขอรับกะ OT นี้",
                        "data": f"action=accept_ot&date={iso_date}",
                        "displayText": f"ฉันขอรับกะ OT วันที่ {date_str}"
                    }
                }
            ]
        }
    }

    return {
        "type": "flex",
        "altText": f"ประกาศหาคนทำ OT {date_str} (ทีมว่าง: {avail})",
        "contents": bubble,
        "quickReply": get_quick_reply_buttons()
    }


def build_team_schedule_flex(team: str, schedule: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Build a 7-day schedule view for a specific team."""
    rows = []
    for item in schedule:
        status = item["status"]
        if "Day" in status:
            color = "#D97706"
            badge = "☀️ เช้า"
        elif "Night" in status:
            color = "#4F46E5"
            badge = "🌙 ดึก"
        else:
            color = "#059669"
            badge = "🏖️ หยุด"

        # short thai date
        parts = item["thai_date"].split("ที่")
        label_date = parts[1].strip() if len(parts) > 1 else item["date"]

        rows.append({
            "type": "box",
            "layout": "horizontal",
            "paddingVertical": "4px",
            "contents": [
                {"type": "text", "text": label_date, "size": "xs", "color": "#4B5563", "flex": 4},
                {"type": "text", "text": f"{badge} ({status.split('(')[0].strip()})", "size": "xs", "weight": "bold", "color": color, "align": "end", "flex": 4}
            ]
        })

    bubble = {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#0F172A",
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": f"ตารางงาน 7 วันข้างหน้า: ทีม {team}",
                    "color": "#38BDF8",
                    "size": "md",
                    "weight": "bold"
                }
            ]
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "xs",
            "contents": rows
        }
    }

    return {
        "type": "flex",
        "altText": f"ตารางกะ 7 วันของทีม {team}",
        "contents": bubble,
        "quickReply": get_quick_reply_buttons()
    }


def build_help_flex_message() -> Dict[str, Any]:
    """Build a Help card showing available commands and examples."""
    bubble = {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#3B82F6",
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "🤖 คู่มือใช้งานบอทปฏิทินกะ",
                    "color": "#FFFFFF",
                    "size": "md",
                    "weight": "bold"
                }
            ]
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {"type": "text", "text": "ท่านสามารถพิมพ์ถามบอทได้ดังนี้:", "size": "xs", "color": "#6B7280"},
                {"type": "text", "text": "1. ถามกะตามวันที่", "size": "sm", "weight": "bold"},
                {"type": "text", "text": "   • \"15 มกราคม 70 กะอะไร\"\n   • \"พรุ่งนี้กะอะไร\"\n   • \"กะวันนี้\"", "size": "xs", "color": "#4B5563", "wrap": True},
                {"type": "text", "text": "2. หาวันว่าง / ประกาศหาคนทำ OT", "size": "sm", "weight": "bold", "margin": "md"},
                {"type": "text", "text": "   • \"หาคนทำ OT วันนี้\"\n   • \"หาคนแทน 15 ม.ค. 70\"", "size": "xs", "color": "#4B5563", "wrap": True},
                {"type": "text", "text": "3. ดูตารางของทีมตัวเอง", "size": "sm", "weight": "bold", "margin": "md"},
                {"type": "text", "text": "   • \"ตารางทีม A\"\n   • \"กะ B สัปดาห์นี้\"", "size": "xs", "color": "#4B5563", "wrap": True},
                {"type": "text", "text": "4. ดูตารางแบบรายเดือน", "size": "sm", "weight": "bold", "margin": "md"},
                {"type": "text", "text": "   • \"ตารางเดือนนี้\"\n   • \"เดือน ม.ค. 70\"\n   • \"ตารางเดือนนี้ กะ A\"", "size": "xs", "color": "#4B5563", "wrap": True}
            ]
        }
    }
    return {
        "type": "flex",
        "altText": "คู่มือการใช้งานบอทปฏิทินกะ",
        "contents": bubble,
        "quickReply": get_quick_reply_buttons()
    }


def build_month_flex_carousel(month_data: Dict[str, Any]) -> Dict[str, Any]:
    """Build a Carousel Flex Message for monthly view."""
    thai_title = month_data["thai_title"]
    team = month_data.get("team")
    weeks = month_data.get("weeks", [])
    stats = month_data.get("team_stats")

    bubbles = []

    # Bubble 1: Overview Bubble
    overview_contents = [
        {
            "type": "text",
            "text": "📊 สรุปภาพรวมประจำเดือน",
            "size": "sm",
            "weight": "bold",
            "color": "#1E3A8A"
        },
        {
            "type": "text",
            "text": f"มีทั้งหมด {month_data['num_days']} วัน ({len(weeks)} สัปดาห์)",
            "size": "xs",
            "color": "#6B7280",
            "margin": "xs"
        }
    ]

    if team and stats:
        overview_contents.append({
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#EFF6FF",
            "cornerRadius": "md",
            "paddingAll": "10px",
            "margin": "md",
            "contents": [
                {
                    "type": "text",
                    "text": f"🎯 สถิติกะของทีม {team}:",
                    "size": "xs",
                    "weight": "bold",
                    "color": "#1E40AF"
                },
                {
                    "type": "text",
                    "text": f"☀️ กะเช้า: {stats['Day']} วัน\n🌙 กะดึก: {stats['Night']} วัน\n🏖️ วันหยุด: {stats['OFF']} วัน",
                    "size": "xs",
                    "color": "#374151",
                    "margin": "sm"
                }
            ]
        })
    else:
        overview_contents.append({
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#F3F4F6",
            "cornerRadius": "md",
            "paddingAll": "10px",
            "margin": "md",
            "contents": [
                {
                    "type": "text",
                    "text": "👉 เลื่อนหน้าจอไปทางขวา",
                    "size": "xs",
                    "weight": "bold",
                    "color": "#374151"
                },
                {
                    "type": "text",
                    "text": "เพื่อดูรายละเอียดแต่ละสัปดาห์ในเดือนนี้",
                    "size": "xs",
                    "color": "#6B7280",
                    "margin": "xs"
                }
            ]
        })

    overview_bubble = {
        "type": "bubble",
        "size": "mega",
        "header": {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": "#1E3A8A",
            "paddingAll": "16px",
            "contents": [
                {
                    "type": "text",
                    "text": "🗓️ ปฏิทินกะรายเดือน",
                    "color": "#93C5FD",
                    "size": "xs",
                    "weight": "bold"
                },
                {
                    "type": "text",
                    "text": f"{thai_title}" + (f" (ทีม {team})" if team else ""),
                    "color": "#FFFFFF",
                    "size": "lg",
                    "weight": "bold",
                    "margin": "xs"
                }
            ]
        },
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": overview_contents
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "xs",
            "contents": [
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {
                        "type": "message",
                        "label": "ดูตารางทีม A",
                        "text": f"ตาราง{thai_title} กะ A"
                    }
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {
                        "type": "message",
                        "label": "ดูตารางทีม B",
                        "text": f"ตาราง{thai_title} กะ B"
                    }
                }
            ]
        }
    }
    bubbles.append(overview_bubble)

    # Week Bubbles (up to 5 weeks)
    for w_idx, week_days in enumerate(weeks):
        start_d = week_days[0]["day"]
        end_d = week_days[-1]["day"]

        rows = []
        for day_item in week_days:
            weekday_short = day_item["weekday_name"][:2]
            d_label = f"{day_item['day']} ({weekday_short})"

            if team:
                status = day_item["team_status"]
                if "Day" in status:
                    badge = "☀️ เช้า"
                    color = "#D97706"
                elif "Night" in status:
                    badge = "🌙 ดึก"
                    color = "#4338CA"
                else:
                    badge = "🏖️ หยุด"
                    color = "#059669"

                rows.append({
                    "type": "box",
                    "layout": "horizontal",
                    "paddingVertical": "3px",
                    "contents": [
                        {"type": "text", "text": d_label, "size": "xs", "color": "#374151", "flex": 3},
                        {"type": "text", "text": badge, "size": "xs", "weight": "bold", "color": color, "align": "end", "flex": 4}
                    ]
                })
            else:
                day_code = day_item["day_shift"]
                night_code = day_item["night_shift"]
                rows.append({
                    "type": "box",
                    "layout": "horizontal",
                    "paddingVertical": "3px",
                    "contents": [
                        {"type": "text", "text": d_label, "size": "xs", "color": "#374151", "flex": 3},
                        {"type": "text", "text": f"☀️ {day_code}", "size": "xxs", "color": "#B45309", "flex": 3},
                        {"type": "text", "text": f"🌙 {night_code}", "size": "xxs", "color": "#4338CA", "flex": 3}
                    ]
                })

        week_bubble = {
            "type": "bubble",
            "size": "mega",
            "header": {
                "type": "box",
                "layout": "vertical",
                "backgroundColor": "#334155",
                "paddingAll": "12px",
                "contents": [
                    {
                        "type": "text",
                        "text": f"สัปดาห์ที่ {w_idx + 1} (วันที่ {start_d} - {end_d})",
                        "color": "#F1F5F9",
                        "size": "sm",
                        "weight": "bold"
                    }
                ]
            },
            "body": {
                "type": "box",
                "layout": "vertical",
                "spacing": "xs",
                "contents": rows
            }
        }
        bubbles.append(week_bubble)

    return {
        "type": "flex",
        "altText": f"ตารางกะรายเดือน {thai_title}",
        "contents": {
            "type": "carousel",
            "contents": bubbles
        },
        "quickReply": get_quick_reply_buttons()
    }

