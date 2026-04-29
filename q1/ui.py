import os
import sys
from pathlib import Path

# Add project root to sys.path to allow running this script directly
root_dir = str(Path(__file__).resolve().parent.parent)
if root_dir not in sys.path:
    sys.path.append(root_dir)

import gradio as gr
from q1.adapters.api_client import VoiceBotAPIClient
from q1.factories.config import API_BASE

# Initialize API client
api = VoiceBotAPIClient(base_url=API_BASE)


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
    # --- Health bar ---
    with gr.Row():
        health_btn = gr.Button("Check Server Status", variant="secondary", scale=1)
        health_out = gr.Textbox(label="Server Status", scale=3, interactive=False)
    
    async def run_health():
        return await api.health_check()
    
    health_btn.click(run_health, outputs=health_out)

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

            async def run_chat(text):
                return await api.extract_text(text)

            chat_btn.click(run_chat, inputs=chat_input, outputs=chat_output, concurrency_limit=20)
            chat_input.submit(run_chat, inputs=chat_input, outputs=chat_output, concurrency_limit=20)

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

            async def run_audio_extract(audio, lang_label, sr):
                lang_code = LANG_MAP.get(lang_label, "en")
                return await api.extract_audio(audio, lang_code, sr)

            audio_btn.click(
                run_audio_extract,
                inputs=[audio_input, audio_lang, audio_sr],
                outputs=audio_output,
                concurrency_limit=20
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

            async def run_pipeline(audio_path, lang_label, speed, gender):
                lang_code = LANG_MAP.get(lang_label, "en")
                return await api.voice_pipeline(audio_path, lang_code, speed, gender)

            pipe_btn.click(
                run_pipeline,
                inputs=[pipe_audio_input, pipe_lang, pipe_speed, pipe_gender],
                outputs=[pipe_audio_out, pipe_status],
                concurrency_limit=20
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

            async def run_tts(text, lang_label, speed, gender):
                lang_code = LANG_MAP.get(lang_label, "en")
                return await api.synthesize_speech(text, lang_code, speed, gender)

            tts_btn.click(
                run_tts,
                inputs=[tts_input, tts_lang, tts_speed, tts_gender],
                outputs=[tts_audio, tts_status],
                concurrency_limit=20
            )


if __name__ == "__main__":
    from q1.factories.config import UI_PORT
    demo.queue(default_concurrency_limit=20)
    demo.launch(server_port=UI_PORT, share=True)
