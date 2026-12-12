# 🗓️ Patika — Shift Calendar, Support Shifts & AI Voice Assistant

ระบบผู้ช่วยตารางเวรกะ **4 กลุ่ม 2 ผลัด (A, B, C, D / เช้า-ดึก) วงรอบ 8 วัน** พร้อมหน้าเว็บปฏิทิน, มุมมองการ์ด, ตารางเสริมกะแบบดรอปดาวน์, สั่งงานด้วยเสียง **Gemini AI**, บันทึกรูปภาพ 3:2 และ **LINE Bot** สำหรับเช็กกะและหาคนทำ OT

---

## ✨ ฟีเจอร์หลัก

1. **🗓️ ปฏิทินกะรวม (`/calendar`) + สวิตช์สลับโหมด `[ 🗓️ ปฏิทิน | 🃏 การ์ด ]`**
   * ตารางปฏิทิน 7 วันมาตรฐาน (อาทิตย์–เสาร์) แยกดรอปดาวน์เลือกเดือน/ปี และฟิลเตอร์ทีม A, B, C, D
   * **มุมมองการ์ด (Center-Focus Carousel):** เลื่อนซ้าย-ขวาได้ ซิงค์วันที่แบบ 2 ทางกับ Date Picker และ URL
   * **📸 บันทึกรูปภาพ:** ส่งออกหน้าปฏิทินเป็นไฟล์ `.png` อัตราส่วน **3:2** เต็มกรอบ (3000 × 2000 px)
2. **🎤 สั่งงานด้วยเสียงด้วย Gemini AI (`/api/ai-voice`)**
   * กดไมค์พูดภาษาไทยธรรมชาติ เช่น *"วันที่ 15 เดือนมีนากะอะไร"*, *"อีก 5 วันทีมเอเข้ากะไหน"*, *"หาคนทำโอทีวันที่ 15 มกรา 70"*
   * วิ่งไปเปิดหน้าปฏิทิน/การ์ดของวันที่นั้นทันที พร้อมอ่านคำตอบออกเสียงภาษาไทย (เปิด/ปิดเสียงได้)
3. **👥 ตารางเสริมกะ ทีม A (`/support-calendar`)**
   * แสดงรอบเสริม **กะ D เช้า** และ **กะ B ดึก** พร้อมดรอปดาวน์เปลี่ยนชื่อและบันทึกอัตโนมัติ
   * สรุปจำนวนกะเสริมของแต่ละคน (Workload Distribution)
   * จัดการรายชื่อ: เพิ่ม/ลบ, **เปลี่ยนชื่อแทนที่ทุกจุดทันที**, และ **สลับตำแหน่งงานระหว่าง 2 คนในคลิกเดียว**
   * รองรับการ **📸 บันทึกรูปภาพ 3:2**
4. **🤖 LINE Official Account Bot (`/webhook`)**
   * ตอบกลับด้วย LINE Flex Message แยกสีกะเช้า ☀️ กะดึก 🌙 วันหยุด 🏖️
   * ค้นหาทีมที่ว่างทำ OT พร้อมปุ่มกดยืนยันรับกะ และรองรับการเชิญเข้ากลุ่ม LINE

---

## 📌 กฎการวนกะ (Shift Rotation Logic)

* **วันเริ่มต้นรอบ (Base Date):** 1 พฤศจิกายน 2569 (`2026-11-01`)
* **ความยาวรอบ:** 8 วัน (เช้า 2 วัน → หยุด 3 วัน → ดึก 2 วัน → หยุด 1 วัน)
* **เวลาเข้างาน:**
  * ☀️ **กะเช้า (Day / OM01):** `08:00 - 20:00 น.`
  * 🌙 **กะดึก (Night / ON01):** `20:00 - 08:00 น.`

---

## 📁 โครงสร้างโปรเจกต์

```
.
├── main.py               # FastAPI Server (Web Views, REST API, AI Voice, LINE Webhook)
├── shift_engine.py       # แกนคำนวณรอบกะ 8 วัน และค้นหาทีมว่างทำ OT
├── support_engine.py     # ระบบจัดตารางเสริมกะ, สลับตำแหน่ง และบันทึกข้อมูล
├── ai_voice.py           # เชื่อมต่อ Gemini AI สำหรับรับคำสั่งเสียงและภาษาธรรมชาติ
├── date_parser.py        # วิเคราะห์วันที่ภาษาไทย (พ.ศ./ค.ศ.) และแยกคำสั่ง
├── calendar_view.py      # หน้าเว็บปฏิทินกะรวม + มุมมองการ์ด + ปุ่มเสียง AI + Export 3:2
├── support_view.py       # หน้าเว็บตารางเสริมกะพร้อมดรอปดาวน์และ Modal จัดการรายชื่อ
├── flex_messages.py      # สร้างการ์ด LINE Flex Message และ Quick Reply
├── test_all.py           # สคริปต์ทดสอบระบบ
├── requirements.txt      # Python dependencies
├── render.yaml           # ตั้งค่า Deploy บน Render.com
└── .env.example          # ตัวอย่างการตั้งค่า Environment Variables
```

---

## 🚀 วิธีติดตั้งและรันบนเครื่อง

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# ใส่ GEMINI_API_KEY และ LINE Token ในไฟล์ .env
uvicorn main:app --reload --port 8000
```

เปิดใช้งานในเบราว์เซอร์:
* ปฏิทินกะรวม & การ์ด: `http://localhost:8000/calendar`
* ตารางเสริมกะ ทีม A: `http://localhost:8000/support-calendar`

---

## ☁️ การ Deploy ออนไลน์ (Render.com)

1. เชื่อมต่อ Repository นี้เข้ากับ [Render.com](https://render.com/) (Web Service)
2. ตั้งค่า Environment Variables ในหน้า Dashboard ของ Render:
   * `GEMINI_API_KEY`
   * `LINE_CHANNEL_ACCESS_TOKEN` *(ถ้าใช้ LINE Bot)*
   * `LINE_CHANNEL_SECRET` *(ถ้าใช้ LINE Bot)*
3. กด Deploy เพื่อรับลิงก์ HTTPS ใช้งาน 24 ชม.
