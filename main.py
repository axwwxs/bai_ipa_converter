"""Tkinter desktop GUI for Bai romanization to IPA and offline speech."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from data.mappings import DIALECT_CENTRAL, DIALECT_LABELS, DIALECT_SOUTHERN
from src.audio_manager import AudioManager
from src.converter import convert_text, format_ipa

DIALECT_BY_LABEL = {label: key for key, label in DIALECT_LABELS.items()}
BACKENDS = {"eSpeak NG Backend": "espeak-ng", "Kokoro-TTS Backend": "kokoro"}


class BaiIPAApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Bai IPA Converter and Offline TTS")
        self.geometry("860x560")
        self.minsize(760, 480)
        self.audio = None
        self.ipa_tokens: list[str] = []
        self._build_ui()

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=16)
        root.pack(fill=tk.BOTH, expand=True)

        ttk.Label(root, text="Bai IPA Converter", font=("TkDefaultFont", 18, "bold")).pack(anchor=tk.W)
        ttk.Label(root, text="Enter clean, space-separated Bai words from the 1993 phonetic alphabet.").pack(anchor=tk.W, pady=(4, 12))

        controls = ttk.Frame(root)
        controls.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(controls, text="Dialect:").grid(row=0, column=0, sticky=tk.W)
        self.dialect_var = tk.StringVar(value=DIALECT_LABELS[DIALECT_SOUTHERN])
        ttk.Combobox(controls, textvariable=self.dialect_var, values=list(DIALECT_BY_LABEL), state="readonly", width=44).grid(row=0, column=1, padx=(8, 24), sticky=tk.W)

        ttk.Label(controls, text="TTS Backend:").grid(row=0, column=2, sticky=tk.W)
        self.backend_var = tk.StringVar(value="eSpeak NG Backend")
        ttk.Combobox(controls, textvariable=self.backend_var, values=list(BACKENDS), state="readonly", width=24).grid(row=0, column=3, padx=(8, 0), sticky=tk.W)

        ttk.Label(root, text="Bai input:").pack(anchor=tk.W)
        self.input_text = tk.Text(root, height=7, wrap=tk.WORD)
        self.input_text.pack(fill=tk.BOTH, expand=True, pady=(4, 10))
        self.input_text.insert("1.0", "juix six paz ma")
        self.input_text.bind("<<Modified>>", self._on_modified)

        button_row = ttk.Frame(root)
        button_row.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(button_row, text="Convert to IPA", command=self.convert).pack(side=tk.LEFT)
        ttk.Button(button_row, text="Play Word-by-Word Sequence", command=lambda: self.play(False)).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_row, text="Synthesize Complete Sentence Flow", command=lambda: self.play(True)).pack(side=tk.LEFT)

        ttk.Label(root, text="IPA output:").pack(anchor=tk.W)
        self.output_var = tk.StringVar(value="/ /")
        ttk.Label(root, textvariable=self.output_var, font=("TkDefaultFont", 16), wraplength=800, relief=tk.SUNKEN, padding=10).pack(fill=tk.X, pady=(4, 10))

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(root, textvariable=self.status_var).pack(anchor=tk.W)
        self.convert()

    def _on_modified(self, event=None) -> None:
        if self.input_text.edit_modified():
            self.input_text.edit_modified(False)
            self.convert()

    def _dialect(self) -> str:
        return DIALECT_BY_LABEL.get(self.dialect_var.get(), DIALECT_SOUTHERN)

    def convert(self) -> None:
        try:
            self.ipa_tokens = convert_text(self.input_text.get("1.0", tk.END).strip(), self._dialect())
            self.output_var.set(format_ipa(self.ipa_tokens))
            self.status_var.set(f"Converted {len(self.ipa_tokens)} token(s).")
        except Exception as exc:
            self.ipa_tokens = []
            self.output_var.set("/ conversion error /")
            self.status_var.set(str(exc))

    def _audio_manager(self) -> AudioManager:
        if self.audio is None:
            self.audio = AudioManager()
        return self.audio

    def play(self, sentence_flow: bool) -> None:
        self.convert()
        if not self.ipa_tokens:
            messagebox.showwarning("No IPA", "Enter valid Bai text before synthesis.")
            return
        backend = BACKENDS[self.backend_var.get()]
        self.status_var.set("Synthesizing audio...")
        self._audio_manager().synthesize_and_play_async(self.ipa_tokens, backend, sentence_flow, self._audio_done)

    def _audio_done(self, path, error) -> None:
        def update() -> None:
            if error:
                self.status_var.set(str(error))
                messagebox.showerror("Audio synthesis failed", str(error))
            else:
                self.status_var.set(f"Playing {path}")
        self.after(0, update)


if __name__ == "__main__":
    BaiIPAApp().mainloop()
