import streamlit as st
import pandas as pd
import google.generativeai as genai
import io

# -------------------- Sidebar --------------------
st.sidebar.title("🔑 API Key")
gemini_key = st.sidebar.text_input("Google Gemini API Key", type="password")

if not gemini_key:
    st.warning("กรุณาใส่ Gemini API Key ก่อนใช้งาน")
    st.stop()

genai.configure(api_key=gemini_key)

gemini = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    safety_settings=[
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_SEXUAL", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_DANGEROUS", "threshold": "BLOCK_NONE"},
    ]
)

# -------------------- UI --------------------
st.title("📘 Text Difficulty Analyzer + Vocabulary Builder (Gemini Only)")
st.write("วิเคราะห์ระดับความยากของข้อความ + สร้างตารางคำศัพท์ยาก (ใช้ Gemini เพียงอย่างเดียว)")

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

    with st.spinner("กำลังประมวลผลด้วย Gemini…"):

        # ---------- Gemini: Difficulty Analysis ----------
        prompt_difficulty = f"""
You are an expert in applied linguistics.

Analyze the following English text:

1. Split the text into sentences.
2. Assign CEFR levels (A1–C2) for each sentence.
3. Explain why each sentence is easy or difficult.
4. Provide an overall CEFR score for the whole passage.

TEXT:
{text}
"""

        result_diff = gemini.generate_content(prompt_difficulty)
        difficulty_report = result_diff.text or result_diff.candidates[0].content.parts[0].text

        # ---------- Gemini: Vocabulary Extraction (CSV format) ----------
        prompt_vocab = f"""
Extract the 15 most difficult vocabulary items from the following text.

For each item output:
- word
- part of speech
- Thai meaning
- English example sentence
- CEFR difficulty (A2–C2)

Return the output STRICTLY in CSV format with header:
word,pos,meaning,example,difficulty

TEXT:
{text}
"""

        result_vocab = gemini.generate_content(prompt_vocab)
        csv_text = result_vocab.text or result_vocab.candidates[0].content.parts[0].text

        vocab_df = pd.read_csv(io.StringIO(csv_text))

        # -------------------- Output --------------------
        st.subheader("🔎 Text Difficulty Analysis")
        st.write(difficulty_report)

        st.subheader("📚 Vocabulary List (15 Difficult Words)")
        st.dataframe(vocab_df)

        st.download_button(
            "Download Vocabulary CSV",
            data=vocab_df.to_csv(index=False),
            file_name="vocab_list.csv",
            mime="text/csv"
        )
