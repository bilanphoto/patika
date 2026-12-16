/**
 * ============================================================
 * Patika Shift Calendar — Google Apps Script Proxy for Gemini AI
 * ============================================================
 * วิธีติดตั้ง (ใช้เวลา ~2 นาที):
 * 1. เปิด Google Sheets ใหม่ -> เมนู "ส่วนขยาย (Extensions)" -> "Apps Script"
 * 2. ลบโค้ดเดิมออกทั้งหมด แล้ววางโค้ดนี้ลงไป แล้วกดบันทึก (Ctrl/Cmd + S)
 * 3. ตั้งค่า API Key อย่างปลอดภัย (ซ่อนจากหน้าเว็บ 100%):
 *    - กดไอคอนเฟือง "การตั้งค่าโปรเจกต์ (Project Settings)" ทางซ้าย
 *    - เลื่อนลงไปที่ "พร็อพเพอร์ตี้สคริปต์ (Script Properties)" -> กด "เพิ่มพร็อพเพอร์ตี้สคริปต์"
 *    - พร็อพเพอร์ตี้ (Property): GEMINI_API_KEY
 *    - ค่า (Value): <วาง Gemini API Key ของท่าน>
 *    - กด "บันทึกพร็อพเพอร์ตี้สคริปต์"
 * 4. กดปุ่มสีน้ำเงินมุมขวาบน "ทำให้ใช้งานได้ (Deploy)" -> "การทำให้ใช้งานได้รายการใหม่ (New deployment)"
 *    - เลือกประเภท (รูปเฟือง): "เว็บแอป (Web app)"
 *    - ดำเนินการในฐานะ (Execute as): "ฉัน (Me)"
 *    - ผู้ที่มีสิทธิ์เข้าถึง (Who has access): "ทุกคน (Anyone)"
 *    - กด "ทำให้ใช้งานได้ (Deploy)" -> อนุญาตสิทธิ์ (Authorize)
 * 5. คัดลอก "URL ของเว็บแอป" (https://script.google.com/macros/s/.../exec) มาใส่ในระบบ!
 */

const GEMINI_MODEL = "gemini-3.5-flash-lite";

function doGet(e) {
  return ContentService
    .createTextOutput(JSON.stringify({ status: "online", service: "Patika Gemini Voice Proxy" }))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  try {
    const apiKey = PropertiesService.getScriptProperties().getProperty("GEMINI_API_KEY");
    if (!apiKey) {
      return jsonResponse({ error: "ยังไม่ได้ตั้งค่า GEMINI_API_KEY ใน Script Properties" });
    }

    const body = JSON.parse(e.postData.contents || "{}");
    const prompt = body.prompt || "";
    const audioBase64 = body.audioBase64 || "";
    const mimeType = body.mimeType || "audio/mp4";
    const textQuery = body.textQuery || "";

    const parts = [];
    if (audioBase64) {
      parts.push({
        inline_data: {
          mime_type: mimeType.split(";")[0].trim(),
          data: audioBase64
        }
      });
      parts.push({ text: prompt });
    } else if (textQuery) {
      parts.push({ text: prompt + '\n\nข้อความผู้ใช้: "' + textQuery + '"' });
    } else {
      return jsonResponse({ error: "ไม่พบข้อมูลเสียงหรือข้อความ" });
    }

    const geminiUrl = "https://generativelanguage.googleapis.com/v1beta/models/" +
      GEMINI_MODEL + ":generateContent?key=" + encodeURIComponent(apiKey);

    const resp = UrlFetchApp.fetch(geminiUrl, {
      method: "post",
      contentType: "application/json",
      muteHttpExceptions: true,
      payload: JSON.stringify({
        contents: [{ parts: parts }],
        generationConfig: {
          responseMimeType: "application/json",
          temperature: 0
        }
      })
    });

    const statusCode = resp.getResponseCode();
    const respText = resp.getContentText();
    const data = JSON.parse(respText);

    if (statusCode !== 200) {
      return jsonResponse({ error: (data.error && data.error.message) || ("Gemini HTTP " + statusCode) });
    }

    const candidateParts = (data.candidates && data.candidates[0] && data.candidates[0].content && data.candidates[0].content.parts) || [];
    const rawText = candidateParts
      .map(function (p) { return p.text || ""; })
      .join("")
      .trim()
      .replace(/^```json\s*/i, "")
      .replace(/^```\s*/i, "")
      .replace(/```$/i, "")
      .trim();

    const parsed = JSON.parse(rawText);
    return jsonResponse({ ok: true, result: parsed });
  } catch (err) {
    return jsonResponse({ error: String(err) });
  }
}

function jsonResponse(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
