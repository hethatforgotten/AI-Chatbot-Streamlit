import streamlit as st
import requests
import os

# -------------------------------
# Konfigurasi
# -------------------------------
st.set_page_config(page_title="AI Chatbot", page_icon="🤖")

if "messages" not in st.session_state:
    st.session_state.messages = []

# API Key (harus diset via secrets atau environment variable)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY")

# -------------------------------
# UI Sidebar
# -------------------------------
st.sidebar.title("⚙️ Pengaturan")

# Mapping nama orang -> model AI
model_map = {
    "Andi (Cepat & Ringan)": "mistralai/mistral-7b-instruct",
    "Budi (Lebih Cerdas)": "mistralai/mixtral-8x7b-instruct",
    "Siti (Ramah)": "nousresearch/nous-hermes-2-mistral-7b-dpo",
    "Dewi (Kreatif)": "gryphe/mythomax-l2-13b"
}

chosen_name = st.sidebar.selectbox("Pilih Asisten AI", list(model_map.keys()))
model = model_map[chosen_name]

st.sidebar.write("Gunakan API Key dari [OpenRouter](https://openrouter.ai).")
if not OPENROUTER_API_KEY:
    st.sidebar.error("⚠️ Masukkan API Key Anda dulu.")
    st.stop()

# -------------------------------
# Fungsi panggil API
# -------------------------------
def ask_openrouter(prompt, model):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}]
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code != 200:
        return f"❌ Error {response.status_code}: {response.text}"

    return response.json()["choices"][0]["message"]["content"]

# -------------------------------
# UI Chat
# -------------------------------
st.title("🤖 AI Chatbot")

# Tampilkan riwayat chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input pengguna
if prompt := st.chat_input("Ketik pesan..."):
    # Tambahkan pesan user ke riwayat
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Dapatkan respon dari AI
    with st.chat_message("assistant"):
        with st.spinner(f"{chosen_name} sedang mengetik..."):
            answer = ask_openrouter(prompt, model)
            st.markdown(answer)

    # Simpan ke riwayat
    st.session_state.messages.append({"role": "assistant", "content": answer})