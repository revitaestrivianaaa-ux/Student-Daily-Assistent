import json
import streamlit as st
from openai import OpenAI
from db import fetch_rows

def build_context():
    schedules = fetch_rows("schedules", "day")
    tasks = fetch_rows("tasks", "due_date")
    transactions = fetch_rows("transactions", "transaction_date", True)
    notes = fetch_rows("notes", "updated_at", True)
    # Batasi konteks agar percakapan tetap ringkas.
    return {
        "jadwal_kuliah": schedules[:40],
        "tugas": tasks[:60],
        "transaksi_terbaru": transactions[:60],
        "catatan_terbaru": [
            {"title": n.get("title"), "subject": n.get("subject"), "content": (n.get("content") or "")[:1200]}
            for n in notes[:10]
        ],
    }

def ask_ai(question, history):
    api_key = st.secrets.get("OPENAI_API_KEY", "")
    model = st.secrets.get("OPENAI_MODEL", "gpt-4.1-mini")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY belum diatur di Streamlit secrets.")
    client = OpenAI(api_key=api_key)
    context = build_context()
    system_prompt = (
        "Kamu adalah Student Daily Assistant, asisten pribadi mahasiswa berbahasa Indonesia. "
        "Jawab ramah, jelas, praktis, dan tidak mengarang data. Gunakan konteks data pengguna "
        "untuk membantu mengatur jadwal, memprioritaskan tugas, dan memahami pola keuangan. "
        "Jika data tidak tersedia, katakan bahwa datanya belum ada. Jangan mengklaim telah "
        "mengubah atau menyimpan data; aplikasi belum memberi izin AI melakukan tindakan tersebut. "
        "Jaga privasi dan jangan meminta password atau API key.\n\n"
        "DATA PENGGUNA (JSON):\n" + json.dumps(context, ensure_ascii=False, default=str)
    )
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history[-10:])
    messages.append({"role": "user", "content": question})
    response = client.chat.completions.create(model=model, messages=messages, temperature=0.4)
    return response.choices[0].message.content
