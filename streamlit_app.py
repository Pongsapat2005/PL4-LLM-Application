import streamlit as st
import pandas as pd
from openai import OpenAI
import google.generativeai as genai
import io

# -------------------- Sidebar --------------------
st.sidebar.title("🔑 API Keys")
openai_key = st.sidebar.text_input("OpenAI API Key", type="password")
gemini_key = st.sidebar.text_input("Google Gemini API Key", type="password")

if not openai_key or not gemini_key:
    st.warning("กรุณาใส่ API key ให้ครบ")
    st.stop()

client = OpenAI(api_key=openai_key)
genai.configure(api_key=gemini_key)

# ใช้โมเดลที่ปลอดภัยและเข้าถึงได้เสมอ
gemini = genai.GenerativeModel(
    model_name="gemini-pro",
    safety_settings={
        "HARASSMENT": "BLOCK_NONE",
        "HATE_SPEECH": "BLOCK_NONE",
        "SEXUAL": "BLOCK_NONE",
        "DANGEROUS": "BLOCK_NONE"
    }
)

# -------------------- UI --------------------
st.title("📘 Text Difficulty Analyzer + Vocabulary Builder")
st.write("วิเคราะห์ระดับความยากของข้อความภาษาอังกฤษ + สร้างตารางคำศัพท์")

text = st.text_area("ใส่ข้อความภาษาอังกฤษ", height=200)
uploaded = st.file_uploader("หรืออัปโหลด CSV/XLSX (ต้องมีคอลัมน์ text)", ["csv", "xlsx"])

if uploaded:
    if uploaded.name.endswith(".csv"):
        df_input = pd.read_csv(uploaded)
    else:
        df_input = pd.read_excel(uploaded)

    if "text" not in df_input.columns:
        st.error("ไฟล์ต้องมีคอลัมน์ชื่อ text")
        st.stop()

    text = "\n".join(df_input["text"].astype(str))


# -------------------- MAIN PROCESS --------------------
if st.button("Analyze"):
    if not text.strip():
        st.error("กรุณาใส่ข้อความก่อนวิเคราะห์")
        st.stop()

    with st.spinner("กำลังประมวลผล…"):

        # ---------- Gemini: Difficulty ----------
        prompt_gemini = f"""
Analyze the following English text.

1. Split into sentences.
2. Assign CEFR levels A1–C2.
3. Explain difficulty for each sentence.
4. Give an overall CEFR difficulty.

TEXT:
{text}
"""

        gem_result = gemini.generate_content(prompt_gemini)
        difficulty_report = gem_result.text

        # ---------- OpenAI: Vocabulary ----------
        prompt_openai = f"""
Extract the 15 most difficult vocabulary items from the text.

Return STRICTLY in CSV:

word,pos,meaning,example,difficulty

TEXT:
{text}
"""

        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt_openai}]
        )

        csv_result = completion.choices[0].message.content
        vocab_df = pd.read_csv(io.StringIO(csv_result))

        # ---------- Output ----------
        st.subheader("🔎 Text Difficulty (Gemini)")
        st.write(difficulty_report)

        st.subheader("📚 Vocabulary List (OpenAI)")
        st.dataframe(vocab_df)

        st.download_button(
            "Download CSV",
            data=vocab_df.to_csv(index=False),
            file_name="vocab_list.csv",
            mime="text/csv"
        )
