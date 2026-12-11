"""
Audio transcription via Groq's hosted Whisper API (no local model, low RAM)
"""
import logging
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from openai import OpenAI
from config import settings

logger = logging.getLogger(__name__)


def _to_dict(obj) -> Dict[str, Any]:
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    return dict(obj)


class AudioTranscriber:
    def __init__(self, model_size: str = None):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is required for transcription")
        self.model_name = settings.GROQ_WHISPER_MODEL
        self.client = OpenAI(
            api_key=settings.GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1",
            timeout=settings.TRANSCRIPTION_TIMEOUT,
        )

    def transcribe(
        self, audio_path: Path, language: Optional[str] = None, task: str = "transcribe"
    ) -> Dict[str, Any]:
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        logger.info(f"Transcribing via Groq: {audio_path}")
        with open(audio_path, "rb") as f:
            kwargs = {
                "file": f,
                "model": self.model_name,
                "response_format": "verbose_json",
            }
            if language:
                kwargs["language"] = language
            result = self.client.audio.transcriptions.create(**kwargs)

        segments = [_to_dict(s) for s in (getattr(result, "segments", None) or [])]
        return {
            "text": result.text,
            "language": getattr(result, "language", None) or "unknown",
            "duration": getattr(result, "duration", None) or 0,
            "segments": segments,
        }

    async def transcribe_async(self, audio_path: Path, language=None, task="transcribe"):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.transcribe, audio_path, language, task)

    def transcribe_with_timestamps(self, audio_path: Path) -> Dict[str, Any]:
        return self.transcribe(audio_path)

    def get_supported_formats(self) -> list:
        return settings.AUDIO_FORMATS


_transcriber = None


def get_transcriber(model_size: str = None) -> AudioTranscriber:
    global _transcriber
    if _transcriber is None:
        _transcriber = AudioTranscriber()
    return _transcriber