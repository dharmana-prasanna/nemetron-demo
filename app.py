"""Nemotron Voice Assistant (text-in, speech-out).

Type a message, Nemotron replies via NVIDIA's OpenAI-compatible API, and the
reply is spoken aloud with gTTS.
"""

import os
import tempfile

import streamlit as st
from gtts import gTTS
from openai import OpenAI

# Default to the current free Nemotron Nano model. Override with the
# NEMOTRON_MODEL env var (e.g. "nvidia/llama-3.1-nemotron-nano-8b-v1").
NEMOTRON_MODEL = os.environ.get("NEMOTRON_MODEL", "nvidia/nvidia-nemotron-nano-9b-v2")
NVIDIA_BASE_URL = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")

SYSTEM_PROMPT = (
    "You are a concise, friendly voice assistant. Keep replies short and "
    "natural, since they will be read aloud."
)

st.set_page_config(page_title="Nemotron Voice Assistant", page_icon="🎙️")
st.title("🎙️ Nemotron Voice Assistant")


@st.cache_resource
def get_client(api_key: str) -> OpenAI:
    return OpenAI(base_url=NVIDIA_BASE_URL, api_key=api_key)


def ask_nemotron(client: OpenAI, history: list) -> str:
    resp = client.chat.completions.create(
        model=NEMOTRON_MODEL,
        messages=history,
        temperature=0.6,
        top_p=0.95,
        max_tokens=512,
    )
    return (resp.choices[0].message.content or "").strip()


def synthesize_speech(text: str) -> str:
    tts = gTTS(text=text, lang="en")
    tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    tts.save(tmp.name)
    return tmp.name


api_key = os.environ.get("NVIDIA_API_KEY", "")

with st.sidebar:
    st.subheader("Settings")
    if not api_key:
        api_key = st.text_input("NVIDIA API Key", type="password", help="From build.nvidia.com")
    st.caption(f"Model: `{NEMOTRON_MODEL}`")
    if st.button("Clear chat"):
        st.session_state.pop("messages", None)
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

# Replay conversation so far (skip the system prompt).
for msg in st.session_state.messages[1:]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

prompt = st.chat_input("Type a message")

if prompt:
    if not api_key:
        st.error("Enter your NVIDIA API key in the sidebar first.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                client = get_client(api_key)
                reply = ask_nemotron(client, st.session_state.messages)
            except Exception as exc:  # surface API/network errors in the UI
                st.error(f"Request failed: {exc}")
                st.stop()

        st.write(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

        try:
            audio_path = synthesize_speech(reply)
            st.audio(audio_path, format="audio/mp3", autoplay=True)
        except Exception as exc:
            st.warning(f"Could not synthesize speech: {exc}")
