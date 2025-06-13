from faster_whisper import WhisperModel
import numpy as np


class ASR:
    def __init__(self) -> None:
        self.model = WhisperModel(
            "large-v3", device="cuda", compute_type="int8_float16"
        )

        print("created ASR")

    def process(self, ab: bytes) -> str:
        print("processing ASR")
        audio_np = np.frombuffer(ab, dtype=np.int8)
        segments, _ = self.model.transcribe(audio_np, language="he")
        texts = [s.text for s in segments]
        transcribed_text = " ".join(texts)
        return transcribed_text
