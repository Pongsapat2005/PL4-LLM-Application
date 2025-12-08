# 📘 Text Difficulty Analyzer + Vocabulary Builder

NLP application ที่พัฒนาโดยใช้ **OpenAI** และ **Google Gemini** ผ่าน **Streamlit**  
เพื่องาน PA4 วิชา Programming for NLP

## ✨ ฟีเจอร์หลัก
- วิเคราะห์ระดับความยากของข้อความภาษาอังกฤษ (A1–C2)
- อธิบายระดับความยากของแต่ละประโยค
- สร้างตารางคำศัพท์ยาก 15 คำ พร้อม:
  - POS
  - ความหมายภาษาไทย
  - Example sentence
  - CEFR difficulty
- รองรับการอัปโหลดไฟล์ CSV หรือ Excel
- ดาวน์โหลดผลลัพธ์ในรูปแบบ CSV
- ใช้งาน LLM 2 เจ้า ได้แก่:
  - Google Gemini 1.5 Flash → Difficulty Analysis  
  - OpenAI GPT-4o-mini → Vocabulary Extraction  

## 🛠️ วิธีใช้งาน
1. ใส่ OpenAI API Key และ Gemini API Key ใน Sidebar  
2. ใส่ข้อความภาษาอังกฤษ หรืออัปโหลดไฟล์ .csv / .xlsx (ต้องมีคอลัมน์ชื่อ `text`)
3. กด Analyze
4. ดูผลลัพธ์ + ดาวน์โหลด CSV ได้

## 🚀 Deployment
แอปนี้สามารถ deploy ผ่าน **Streamlit Cloud** ได้ทันที

1. สร้าง GitHub repo
2. อัปโหลดไฟล์ทั้งหมด:
   - `streamlit_app.py`
   - `requirements.txt`
   - `README.md`
3. ไปที่ https://share.streamlit.io
4. เลือก repo และไฟล์ `streamlit_app.py`
5. Deploy ได้ทันที

## 👤 ผู้จัดทำ
- ชื่อ: พงศพัศ ลิ้มอำไพ
- รหัสนิสิต: 6730327021
