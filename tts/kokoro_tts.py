
import io
import numpy as np
import soundfile as sf
from kokoro import KPipeline


class KokoroTTS:

    def __init__(self):
        self.pipeline = KPipeline(lang_code="a")

    def generate_audio(self, text, voice="af_heart", speed=1.0):

        if not text or not text.strip():
            raise ValueError("Commentary text is empty")

        audio_chunks = []

        generator = self.pipeline(
            text,
            voice=voice,
            speed=speed
        )

        for _, _, audio in generator:
            if audio is None:
                continue

            if hasattr(audio, "cpu"):
                audio = audio.cpu().numpy()

            audio_chunks.append(np.asarray(audio))

        if not audio_chunks:
            raise RuntimeError("Kokoro could not generate audio")

        final_audio = np.concatenate(audio_chunks)

        buffer = io.BytesIO()

        sf.write(
            buffer,
            final_audio,
            24000,
            format="WAV"
        )

        buffer.seek(0)

        return buffer.getvalue()
