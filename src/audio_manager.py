"""Offline audio synthesis and playback for Bai IPA output."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
from typing import Iterable, Literal

import pygame

BackendName = Literal["espeak-ng", "kokoro"]


class AudioError(RuntimeError):
    """Raised when synthesis or playback fails."""


@dataclass
class AudioManager:
    output_dir: Path = Path(tempfile.gettempdir()) / "bai_ipa_converter"

    def __post_init__(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        if not pygame.mixer.get_init():
            pygame.mixer.init()

    def synthesize(self, ipa_tokens: Iterable[str], backend: BackendName, sentence_flow: bool) -> Path:
        tokens = list(ipa_tokens)
        if not tokens:
            raise AudioError("No IPA tokens to synthesize")
        if backend == "espeak-ng":
            return self._synthesize_espeak(tokens, sentence_flow)
        if backend == "kokoro":
            return self._synthesize_kokoro(tokens, sentence_flow)
        raise AudioError(f"Unknown audio backend: {backend}")

    def play(self, wav_path: Path) -> None:
        if not wav_path.exists():
            raise AudioError(f"Audio file does not exist: {wav_path}")
        pygame.mixer.music.load(str(wav_path))
        pygame.mixer.music.play()

    def synthesize_and_play(self, ipa_tokens: Iterable[str], backend: BackendName, sentence_flow: bool) -> Path:
        path = self.synthesize(ipa_tokens, backend, sentence_flow)
        self.play(path)
        return path

    def synthesize_and_play_async(self, ipa_tokens: Iterable[str], backend: BackendName, sentence_flow: bool, callback) -> None:
        def worker() -> None:
            try:
                path = self.synthesize_and_play(ipa_tokens, backend, sentence_flow)
            except Exception as exc:  # GUI boundary: surface any backend error.
                callback(None, exc)
            else:
                callback(path, None)
        threading.Thread(target=worker, daemon=True).start()

    def _synthesize_espeak(self, tokens: list[str], sentence_flow: bool) -> Path:
        binary = shutil.which("espeak-ng")
        if binary is None:
            raise AudioError("espeak-ng was not found on PATH. Install espeak-ng or choose Kokoro-TTS.")
        utterance = " ".join(f"[[{token}]]" for token in tokens)
        if not sentence_flow:
            utterance = "   ".join(f"[[{token}]]" for token in tokens)
        out = self.output_dir / "bai_espeak.wav"
        cmd = [binary, "-v", "en-us", "-w", str(out), utterance]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise AudioError(result.stderr.strip() or "espeak-ng synthesis failed")
        return out

    def _synthesize_kokoro(self, tokens: list[str], sentence_flow: bool) -> Path:
        try:
            import soundfile as sf
            from kokoro import KPipeline
        except ImportError as exc:
            raise AudioError("Kokoro-TTS dependencies are missing. Install requirements.txt and local model files.") from exc

        ipa_text = " ".join(tokens) if sentence_flow else " . ".join(tokens)
        out = self.output_dir / "bai_kokoro.wav"
        try:
            pipeline = KPipeline(lang_code="a")
            generator = pipeline(ipa_text, voice="af_heart", speed=1.0)
            audio_chunks = [audio for _, _, audio in generator]
            if not audio_chunks:
                raise AudioError("Kokoro generated no audio; verify local neural weights are installed.")
            import numpy as np
            audio = np.concatenate(audio_chunks)
            sf.write(out, audio, 24000)
        except Exception as exc:
            if isinstance(exc, AudioError):
                raise
            raise AudioError(f"Kokoro synthesis failed: {exc}") from exc
        return out
