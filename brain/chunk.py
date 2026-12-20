import json
import os


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks, respecting sentence boundaries.

    Uses Hindi danda (।) and period (.) as sentence delimiters.
    Chunks are approximately `chunk_size` characters, with `overlap` characters
    carried over between consecutive chunks for context continuity.
    """
    if not 0 <= overlap < chunk_size:
        raise ValueError("Require 0 <= overlap < chunk_size")
    chunks = []
    text = text.strip()
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            lower = start + max(overlap, chunk_size // 2)
            stop = max(text.rfind(mark, lower, end) for mark in "।.!?")
            if stop < 0:
                stop = text.rfind(" ", lower, end)
            if stop >= lower:
                end = stop + 1
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
    return chunks


def chunk_transcript(transcript_path: str, output_path: str = None,
                     chunk_size: int = 500, overlap: int = 50) -> str:
    with open(transcript_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    if output_path is None:
        base = os.path.splitext(transcript_path)[0]
        output_path = f"{base}_chunks.json"

    all_chunks = []
    for entry in entries:
        # Handle both audio (chapter) and PDF (page) formats
        section = entry.get("chapter", f"Page {entry.get('page', '?')}")
        section_num = entry.get("chapter_number", entry.get("page", 0))
        book = entry["book"]
        language = entry.get("language", "hi")

        text_chunks = chunk_text(entry["text"], chunk_size, overlap)

        for i, chunk in enumerate(text_chunks):
            safe_book = book.lower().replace(" ", "_")
            safe_section = str(section_num)
            all_chunks.append({
                "chunk_id": f"{safe_book}_s{safe_section}_c{i}",
                "book": book,
                "section": section,
                "section_number": section_num,
                "language": language,
                "chunk_index": i,
                "text": chunk
            })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    print(f"✅ {os.path.basename(transcript_path)}: {len(entries)} sections → {len(all_chunks)} chunks")
    return output_path


if __name__ == "__main__":
    import glob
    transcript_files = glob.glob("data/transcripts/*.json")
    # Skip already chunked files
    transcript_files = [f for f in transcript_files if "_chunks" not in f]

    total_chunks = 0
    for path in sorted(transcript_files):
        chunks_path = path.replace(".json", "_chunks.json")
        chunk_transcript(path, chunks_path)
        with open(chunks_path) as f:
            count = len(json.load(f))
        total_chunks += count

    print(f"\n✅ Total chunks across all books: {total_chunks}")