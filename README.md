# Nemotron Voice Assistant (text-in, speech-out)

A minimal Streamlit chat app: type a message, [NVIDIA Nemotron](https://build.nvidia.com)
replies via the OpenAI-compatible API, and the reply is spoken aloud with
[gTTS](https://pypi.org/project/gTTS/). No microphone / speech-to-text.

## Setup

```bash
pip install -r requirements.txt
```

Get a free API key from [build.nvidia.com](https://build.nvidia.com) and set it:

```bash
export NVIDIA_API_KEY="nvapi-..."
```

(Or copy `.env.example` and export the values. You can also paste the key into
the app's sidebar at runtime.)

## Run

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (usually http://localhost:8501).

## Configuration

Set via environment variables (see `.env.example`):

| Variable          | Default                              | Purpose                          |
| ----------------- | ------------------------------------ | -------------------------------- |
| `NVIDIA_API_KEY`  | (required)                           | Your NVIDIA API key              |
| `NEMOTRON_MODEL`  | `nvidia/nvidia-nemotron-nano-9b-v2`  | Model id from the NVIDIA catalog |
| `NVIDIA_BASE_URL` | `https://integrate.api.nvidia.com/v1`| API endpoint                     |

The original request mentioned `nemotron-3-nano-30b`, which is not a real
catalog id. This app defaults to `nvidia/nvidia-nemotron-nano-9b-v2` (the
current free Nemotron Nano). Alternatives include
`nvidia/llama-3.1-nemotron-nano-8b-v1`. Confirm the exact id on
[build.nvidia.com](https://build.nvidia.com).

## Notes

- gTTS and the NVIDIA API both require internet access at runtime.
- Browser autoplay may need one user interaction first; sending a message
  satisfies this.
- For fully offline speech, swap gTTS for `pyttsx3`.
