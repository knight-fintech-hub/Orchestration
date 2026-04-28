import json
import requests
import gradio as gr

API_BASE = "http://127.0.0.1:1224"


# ---------------------------------------------------------------------------
# API callers
# ---------------------------------------------------------------------------

def call_extract_text(text: str) -> str:
    if not text.strip():
        return "Please enter some text."
    try:
        resp = requests.post(f"{API_BASE}/extract/text", json={"text": text}, timeout=120)
        resp.raise_for_status()
        return json.dumps(resp.json(), indent=2, ensure_ascii=False)
    except Exception as e:
        return f"Error: {e}"


def call_extract_audio(audio_path: str, language: str, sample_rate: int) -> str:
    if not audio_path:
        return "Please upload an audio file."
    try:
        with open(audio_path, "rb") as f:
            resp = requests.post(
                f"{API_BASE}/extract/audio",
                files={"file": (audio_path, f)},
                params={"language": language, "sample_rate": sample_rate},
                timeout=120,
            )
        resp.raise_for_status()
        return json.dumps(resp.json(), indent=2, ensure_ascii=False)
    except Exception as e:
        return f"Error: {e}"


def call_tts_speak(text: str, language: str, speed: float, gender: str):
    if not text.strip():
        return None, "Please enter some text."
    try:
        resp = requests.post(
            f"{API_BASE}/tts/speak",
            json={"text": text, "language": language, "speed": speed, "gender": gender},
            timeout=120,
        )
        resp.raise_for_status()
        # Save audio to temp file
        import tempfile, os
        ext = "wav" if "wav" in resp.headers.get("Content-Type", "") else "mp3"
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
        tmp.write(resp.content)
        tmp.close()
        return tmp.name, "✓ Audio generated successfully"
    except Exception as e:
        return None, f"Error: {e}"


def check_health() -> str:
    try:
        resp = requests.get(f"{API_BASE}/health", timeout=5)
        data = resp.json()
        return (
            f"Status: {data.get('status', 'unknown')}\n"
            f"Model loaded: {data.get('model_loaded')}\n"
            f"CUDA: {data.get('cuda')}"
        )
    except Exception as e:
        return f"Server unreachable: {e}"


# ---------------------------------------------------------------------------
# Language choices (from Devnagri docs)
# ---------------------------------------------------------------------------
LANGUAGES = [
    ("English", "en"), ("Hindi", "hi"), ("Punjabi", "pa"),
    ("Gujarati", "gu"), ("Tamil", "ta"), ("Kannada", "ka"),
    ("Bengali", "bn"), ("Marathi", "mr"), ("Telugu", "te"),
    ("Malayalam", "ml"), ("Assamese", "as"), ("Odia", "or"),
    ("Russian", "ru"), ("French", "fr"),
    ("Arabic - UAE", "ar-AE"), ("Arabic - Saudi Arabia", "ar-SA"),
]
LANG_CHOICES = [f"{name} ({code})" for name, code in LANGUAGES]
LANG_MAP = {f"{name} ({code})": code for name, code in LANGUAGES}


# ---------------------------------------------------------------------------
# Gradio UI
# ---------------------------------------------------------------------------

with gr.Blocks(title="Voice Bot") as demo:

    gr.Markdown("# Voice Bot ")
    gr.Markdown("Powered by **Qwen2.5-7B** + **Smallest AI STT** + **Devnagri TTS**")

    # --- Health bar ---
    with gr.Row():
        health_btn = gr.Button("Check Server Status", variant="secondary", scale=1)
        health_out = gr.Textbox(label="Server Status", scale=3, interactive=False)
    health_btn.click(check_health, outputs=health_out)

    gr.Markdown("---")

    with gr.Tabs():

        # ── Tab 1: Chat with LLM ──────────────────────────────────────────
        with gr.Tab("💬 Chat with LLM"):
            gr.Markdown("Send any text to the Qwen LLM and get a response.")
            with gr.Row():
                with gr.Column():
                    chat_input = gr.Textbox(
                        label="Your message",
                        placeholder="Ask anything...",
                        lines=4,
                    )
                    chat_btn = gr.Button("Send", variant="primary")
                with gr.Column():
                    chat_output = gr.Code(label="LLM Response", language="json", lines=10)

            chat_btn.click(call_extract_text, inputs=chat_input, outputs=chat_output)
            chat_input.submit(call_extract_text, inputs=chat_input, outputs=chat_output)

        # ── Tab 2: Audio → Extract ────────────────────────────────────────
        with gr.Tab("🎙️ Audio Extraction"):
            gr.Markdown("Upload audio → STT transcribes → Qwen LLM extracts structured info.")
            with gr.Row():
                with gr.Column():
                    audio_input = gr.Audio(label="Upload Audio File", type="filepath")
                    with gr.Row():
                        audio_lang = gr.Dropdown(
                            choices=LANG_CHOICES,
                            value="English (en)",
                            label="Language",
                        )
                        audio_sr = gr.Dropdown(
                            choices=[8000, 16000, 24000, 44100, 48000],
                            value=16000,
                            label="Sample Rate (Hz)",
                        )
                    audio_btn = gr.Button("Transcribe & Extract", variant="primary")
                with gr.Column():
                    audio_output = gr.Code(label="Extracted Data", language="json", lines=15)

            def run_audio_extract(audio, lang_label, sr):
                lang_code = LANG_MAP.get(lang_label, "en")
                return call_extract_audio(audio, lang_code, sr)

            audio_btn.click(
                run_audio_extract,
                inputs=[audio_input, audio_lang, audio_sr],
                outputs=audio_output,
            )

        # ── Tab 3: Full Voice Pipeline ────────────────────────────────
        with gr.Tab("🔁 Voice Pipeline"):
            gr.Markdown("Upload audio → STT → LLM → TTS → get spoken response back.")
            with gr.Row():
                with gr.Column():
                    pipe_audio_input = gr.Audio(label="Upload Audio", type="filepath")
                    with gr.Row():
                        pipe_lang = gr.Dropdown(choices=LANG_CHOICES, value="English (en)", label="Language")
                        pipe_gender = gr.Radio(choices=["MALE", "FEMALE"], value="FEMALE", label="Gender")
                        pipe_speed = gr.Slider(minimum=0.3, maximum=4.0, value=1.0, step=0.1, label="Speed")
                    pipe_btn = gr.Button("Run Pipeline", variant="primary")
                with gr.Column():
                    pipe_audio_out = gr.Audio(label="Response Audio", type="filepath")
                    pipe_status = gr.Textbox(label="Status", interactive=False)

            def run_pipeline(audio_path, lang_label, speed, gender):
                if not audio_path:
                    return None, "Please upload an audio file."
                lang_code = LANG_MAP.get(lang_label, "en")
                try:
                    with open(audio_path, "rb") as f:
                        resp = requests.post(
                            f"{API_BASE}/pipeline/voice",
                            files={"file": (audio_path, f)},
                            params={"language": lang_code, "speed": speed, "gender": gender},
                            timeout=180,
                        )
                    resp.raise_for_status()
                    import tempfile
                    ext = "wav" if "wav" in resp.headers.get("Content-Type", "") else "mp3"
                    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}")
                    tmp.write(resp.content)
                    tmp.close()
                    return tmp.name, "✓ Pipeline complete"
                except Exception as e:
                    return None, f"Error: {e}"

            pipe_btn.click(
                run_pipeline,
                inputs=[pipe_audio_input, pipe_lang, pipe_speed, pipe_gender],
                outputs=[pipe_audio_out, pipe_status],
            )

        # ── Tab 4: Text → TTS ─────────────────────────────────────────────
        with gr.Tab("🔊 Text to Speech"):
            gr.Markdown("Type text → Qwen LLM responds → Devnagri TTS speaks the response.")
            with gr.Row():
                with gr.Column():
                    tts_input = gr.Textbox(
                        label="Your message",
                        placeholder="e.g. Tell me about gold loans",
                        lines=4,
                    )
                    with gr.Row():
                        tts_lang = gr.Dropdown(
                            choices=LANG_CHOICES,
                            value="English (en)",
                            label="Language",
                        )
                        tts_gender = gr.Radio(
                            choices=["MALE", "FEMALE"],
                            value="FEMALE",
                            label="Voice Gender",
                        )
                        tts_speed = gr.Slider(
                            minimum=0.3, maximum=4.0, value=1.0, step=0.1,
                            label="Speed",
                        )
                    tts_btn = gr.Button("Generate Speech", variant="primary")
                with gr.Column():
                    tts_audio = gr.Audio(label="Generated Audio", type="filepath")
                    tts_status = gr.Textbox(label="Status", interactive=False)

            def run_tts(text, lang_label, speed, gender):
                lang_code = LANG_MAP.get(lang_label, "en")
                return call_tts_speak(text, lang_code, speed, gender)

            tts_btn.click(
                run_tts,
                inputs=[tts_input, tts_lang, tts_speed, tts_gender],
                outputs=[tts_audio, tts_status],
            )


if __name__ == "__main__":
    demo.launch(server_port=7863, share=True)
