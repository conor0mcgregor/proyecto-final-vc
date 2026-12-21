"""Base temporal compartida por los tres servicios (contrato, no lógica de negocio).

Regla única: el tiempo de un fotograma es tiempo de VÍDEO calculado a partir del
índice de fotograma del vídeo ORIGEN y de su FPS nominal (CFR):

    timestamp_ms = floor(frame_id * 1000 / fps + 0.5)

Se usa ``floor(x + 0.5)`` y no ``round`` para que el redondeo sea idéntico en
cualquier lenguaje (``round`` de Python redondea .5 al par más cercano).
"""

from __future__ import annotations

import math
from collections.abc import Iterator


def frame_to_timestamp_ms(frame_id: int, fps: float) -> int:
    """Milisegundos de vídeo del fotograma ``frame_id`` (base 0)."""
    if fps <= 0:
        raise ValueError("fps debe ser > 0")
    if frame_id < 0:
        raise ValueError("frame_id debe ser >= 0")
    return int(math.floor(frame_id * 1000.0 / fps + 0.5))


def timestamp_ms_to_frame(timestamp_ms: int, fps: float) -> int:
    """Fotograma más cercano a ``timestamp_ms`` (inverso aproximado)."""
    if fps <= 0:
        raise ValueError("fps debe ser > 0")
    return int(math.floor(timestamp_ms * fps / 1000.0 + 0.5))


def analysed_frame_ids(
    frame_count: int,
    frame_stride: int = 1,
    start_frame: int = 0,
    end_frame: int | None = None,
) -> Iterator[int]:
    """Fotogramas que deben aparecer en ``detections.jsonl``.

    Son los ``f`` con ``start_frame <= f <= end_frame`` y
    ``(f - start_frame) % frame_stride == 0``. ``end_frame=None`` significa
    hasta el último fotograma del vídeo.
    """
    if frame_stride < 1:
        raise ValueError("frame_stride debe ser >= 1")
    last = frame_count - 1 if end_frame is None else min(end_frame, frame_count - 1)
    yield from range(start_frame, last + 1, frame_stride)
