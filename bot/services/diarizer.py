import wave

import numpy as np
import sherpa_onnx

from bot.config import settings

_sd: sherpa_onnx.OfflineSpeakerDiarization | None = None


def _get() -> sherpa_onnx.OfflineSpeakerDiarization:
    global _sd
    if _sd is None:
        config = sherpa_onnx.OfflineSpeakerDiarizationConfig(
            segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
                pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(
                    model=settings.diarization_segmentation_model
                ),
            ),
            embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(
                model=settings.diarization_embedding_model
            ),
            clustering=sherpa_onnx.FastClusteringConfig(
                num_clusters=settings.diarization_num_speakers,
                threshold=settings.diarization_threshold,
            ),
            min_duration_on=0.3,
            min_duration_off=0.5,
        )
        if not config.validate():
            raise RuntimeError(
                "Проверьте пути к моделям диаризации в .env (DIARIZATION_*_MODEL)"
            )
        _sd = sherpa_onnx.OfflineSpeakerDiarization(config)
    return _sd


def diarize(wav_path: str) -> list[tuple[float, float, int]]:
    with wave.open(wav_path, "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise RuntimeError("Ожидается моно WAV 16 бит")
        rate = w.getframerate()
        frames = w.readframes(w.getnframes())

    audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0

    sd = _get()
    if rate != sd.sample_rate:
        raise RuntimeError(f"Частота {rate} Гц, нужно {sd.sample_rate} Гц")

    result = sd.process(audio).sort_by_start_time()
    return [(r.start, r.end, r.speaker) for r in result]
