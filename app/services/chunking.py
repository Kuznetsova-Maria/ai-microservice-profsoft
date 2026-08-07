import re


def _split_long_by_words(text: str, size: int, overlap: int) -> list[str]:
    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for word in words:
        add_len = len(word) + (1 if current else 0)
        if current and current_len + add_len > size:
            chunks.append(" ".join(current))
            overlap_words: list[str] = []
            overlap_len = 0
            for w in reversed(current):
                wlen = len(w) + (1 if overlap_words else 0)
                if overlap_len + wlen > overlap:
                    break
                overlap_words.insert(0, w)
                overlap_len += wlen
            current = overlap_words
            current_len = overlap_len

        current.append(word)
        current_len += add_len

    if current:
        chunks.append(" ".join(current))

    return chunks


def _split_into_segments(text: str, size: int) -> list[str]:
    paragraphs = re.split(r"\n\s*\n", text)
    segments: list[str] = []

    for paragraph in paragraphs:
        normalized = " ".join(paragraph.split())
        if not normalized:
            continue

        parts = re.split(r"(?<=[.!?…])\s+", normalized)
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if len(part) > size:
                segments.extend(_split_long_by_words(part, size, 0))
            else:
                segments.append(part)

    return segments


def _overlap_tail(text: str, overlap: int) -> str:
    if overlap <= 0 or not text:
        return ""

    tail = text[-overlap:]
    space_idx = tail.find(" ")
    if space_idx != -1:
        tail = tail[space_idx + 1 :]
    return tail.strip()


def split_text(text: str, size: int, overlap: int) -> list[str]:
    if not text or not text.strip():
        return []

    segments = _split_into_segments(text.strip(), size)
    if not segments:
        return _split_long_by_words(text.strip(), size, overlap)

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for segment in segments:
        segment_len = len(segment) + (1 if current else 0)
        if current and current_len + segment_len > size:
            chunk = " ".join(current)
            chunks.append(chunk)
            tail = _overlap_tail(chunk, overlap)
            current = [tail] if tail else []
            current_len = len(tail)

        if current and current_len + segment_len > size:
            chunk = " ".join(current)
            chunks.append(chunk)
            tail = _overlap_tail(chunk, overlap)
            current = [tail] if tail else []
            current_len = len(tail)

        current.append(segment)
        current_len += len(segment) + (1 if len(current) > 1 else 0)

    if current:
        chunks.append(" ".join(current))

    return chunks
