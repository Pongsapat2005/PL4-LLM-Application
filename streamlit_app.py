import streamlit as st
import pandas as pd
from openai import OpenAI
import google.generativeai as genai
import io

# ------------------------- Sidebar -------------------------
st.sidebar.title("🔑 API Keys")
openai_key = st.sidebar.text_input("OpenAI API Key", type="password")
gemini_key = st.sidebar.text_input("Google Gemini API Key", type="password")

if not openai_key or not gemini_key:
    st.warning("กรุณากรอก API key ของทั้ง OpenAI และ Gemini ก่อนเริ่มใช้งาน")
    st.stop()

client = OpenAI(api_key=openai_key)
genai.configure(api_key=gemini_key)
gemini = genai.GenerativeModel("gemini-1.5-flash")

# ------------------------- UI -------------------------
st.title("📘 Text Difficulty Analyzer + Vocabulary Builder")
st.write("แอปวิเคราะห์ระดับความยากของข้อความภาษาอังกฤษ พร้อมสร้างตารางคำศัพท์ยาก")

text = st.text_area("ใส่ข้อความภาษาอังกฤษที่ต้องการวิเคราะห์", height=230)

uploaded = st.file_uploader("หรืออัปโหลดไฟล์ .csv / .xlsx (ต้องมีคอลัมน์ชื่อ text)", type=["csv", "xlsx"])

if uploaded:
    if uploaded.name.endswith(".csv"):
        df_input = pd.read_csv(uploaded)
    else:
        df_input = pd.read_excel(uploaded)

    if "text" not in df_input.columns:
        st.error("ไฟล์ต้องมีคอลัมน์ชื่อ 'text'")
        st.stop()

    text = "\n".join(df_input["text"].astype(str).tolist())


# ------------------------- MAIN BUTTON -------------------------
if st.button("Analyze"):
    if not text.strip():
        st.error("กรุณาใส่ข้อความก่อนวิเคราะห์")
        st.stop()

    with st.spinner("กำลังประมวลผลด้วย LLM… ⏳"):

        # ============= GEMINI: Text Difficulty Analysis =============
        prompt_gemini = f"""
You are an expert in applied linguistics.

Analyze the following English text and perform these tasks:

1. Split the text into sentences.
2. For each sentence, classify its difficulty level using CEFR levels: A1, A2, B1, B2, C1, or C2.
3. Give a short explanation of what makes each sentence easy or difficult.
4. Give an overall difficulty score for the whole passage and explain why.

Return the answer in a well-structured format.

TEXT:
{text}
"""

        gem_result = gemini.generate_content(prompt_gemini)
        difficulty_report = gem_result.text

        # ============= OPENAI: Vocabulary Extraction =============
        prompt_openai = f"""
Extract the 15 most difficult vocabulary items from the text below.

For each vocabulary item, generate:
- word
- part of speech (POS)
- Thai meaning
- an English example sentence
- CEFR difficulty level (A2–C2)

Return the output STRICTLY in CSV format with header:
word,pos,meaning,example,difficulty

TEXT:
{text}
"""

        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt_openai}]
        )

        csv_result = completion.choices[0].message.content

        # อ่าน CSV จากข้อความ
        vocab_df = pd.read_csv(io.StringIO(csv_result))

        # ----------------- Output -----------------
        st.subheader("🔎 Text Difficulty Analysis (Gemini)")
        st.write(difficulty_report)

        st.subheader("📚 Vocabulary List (OpenAI)")
        st.dataframe(vocab_df, use_container_width=True)

        # download button
        st.download_button(
            "Download Vocabulary CSV",
            data=vocab_df.to_csv(index=False),
            file_name="vocab_list.csv",
            mime="text/csv"
        )
