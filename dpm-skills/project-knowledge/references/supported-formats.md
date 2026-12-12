# Supported Formats & Extraction Architecture

`scripts/project_kb.py` uses Python's standard library (`zipfile`, `xml.etree.ElementTree`, `zlib`) so teammates can run it without creating virtual environments or installing third-party packages:

1. **Office Open XML (`.pptx`, `.docx`, `.xlsx`):**
   - `.pptx`: Reads `ppt/slides/slideN.xml` in slide order and appends `ppt/notesSlides/notesSlideN.xml` speaker notes when present.
   - `.docx`: Walks `word/document.xml` paragraphs and splits chunks whenever a `Heading` or `Title` paragraph style is encountered.
   - `.xlsx`: Resolves `xl/sharedStrings.xml` and `xl/workbook.xml` sheet names, extracting each worksheet tab as pipe-delimited rows under `Tab: <Sheet Name>`.
2. **PDF (`.pdf`):**
   - Uses `pdftotext -layout` automatically when available on the host OS, and falls back to a built-in pure-Python `zlib` stream parser scanning `/FlateDecode` content streams for text operators.
3. **Incremental Fingerprinting:**
   - Stores `{file_path: {mtime, size, modified_date, artifact_type}}` inside `outputs/knowledge-index.json`. Any file whose `mtime` or `size` changes is re-parsed automatically on the next `query` call.
