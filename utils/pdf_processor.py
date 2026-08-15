import io
import re
from typing import List, Dict, Any
from pypdf import PdfReader


def extract_text_from_pdf(pdf_file) -> List[Dict[str, Any]]:
    """
    Extracts text page by page from an uploaded PDF file or file path.
    Returns a list of dictionaries with page content and metadata.
    """
    documents = []
    
    try:
        # Handle Streamlit UploadedFile or file path / bytes
        if hasattr(pdf_file, "read"):
            file_bytes = io.BytesIO(pdf_file.read())
            # Reset pointer for subsequent reads if needed
            pdf_file.seek(0)
            reader = PdfReader(file_bytes)
            file_name = getattr(pdf_file, "name", "uploaded_document.pdf")
        elif isinstance(pdf_file, str):
            reader = PdfReader(pdf_file)
            file_name = pdf_file.split("/")[-1]
        else:
            raise ValueError("Unsupported PDF input type.")

        if len(reader.pages) == 0:
            raise ValueError("The uploaded PDF has 0 pages.")

        for page_num, page in enumerate(reader.pages, start=1):
            raw_text = page.extract_text() or ""
            cleaned = clean_text(raw_text)
            if cleaned:
                documents.append({
                    "text": cleaned,
                    "metadata": {
                        "source": file_name,
                        "page": page_num,
                        "total_pages": len(reader.pages)
                    }
                })
                
        if not documents:
            raise ValueError("No extractable text found in PDF. It might be scanned or image-only.")
            
        return documents

    except Exception as e:
        raise RuntimeError(f"Error processing PDF '{getattr(pdf_file, 'name', 'file')}': {str(e)}")


def clean_text(text: str) -> str:
    """
    Cleans raw extracted text by removing redundant whitespaces,
    normalizing newlines, and stripping invisible control characters.
    """
    if not text:
        return ""
    
    # Replace weird unicode spaces with regular space
    text = re.sub(r'[\u00a0\u2000-\u200b\u2028\u2029]', ' ', text)
    # Fix broken hyphenated words at line endings (e.g. "inter-\nview" -> "interview")
    text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
    # Replace multiple newlines with double newline (paragraph boundary)
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Replace multiple inline spaces with single space
    text = re.sub(r'[ \t]{2,}', ' ', text)
    
    return text.strip()


def chunk_text(
    documents: List[Dict[str, Any]],
    chunk_size: int = 750,
    chunk_overlap: int = 150
) -> List[Dict[str, Any]]:
    """
    Splits document pages into overlapping chunks using recursive boundary splitting.
    Preserves document metadata and assigns unique chunk IDs.
    """
    chunks = []
    chunk_id = 0
    separators = ["\n\n", "\n", ". ", "? ", "! ", " ", ""]

    def _split_into_chunks(text: str, max_size: int, overlap: int) -> List[str]:
        if len(text) <= max_size:
            return [text] if text.strip() else []
        
        # Find best separator
        split_sep = ""
        for sep in separators:
            if sep in text:
                split_sep = sep
                break
        
        if not split_sep:
            # Force hard split if no separator found
            return [text[i:i + max_size] for i in range(0, len(text), max_size - overlap)]
        
        splits = text.split(split_sep)
        result = []
        current_chunk = []
        current_len = 0
        
        for piece in splits:
            piece_len = len(piece) + len(split_sep)
            if current_len + piece_len > max_size and current_chunk:
                merged = split_sep.join(current_chunk).strip()
                if merged:
                    result.append(merged)
                
                # Keep overlap from previous parts
                while current_chunk and current_len > overlap:
                    popped = current_chunk.pop(0)
                    current_len -= (len(popped) + len(split_sep))
            
            current_chunk.append(piece)
            current_len += piece_len
            
        if current_chunk:
            merged = split_sep.join(current_chunk).strip()
            if merged:
                result.append(merged)
                
        return result

    for doc in documents:
        page_text = doc["text"]
        page_meta = doc["metadata"]
        page_chunks = _split_into_chunks(page_text, chunk_size, chunk_overlap)
        
        for idx, piece in enumerate(page_chunks):
            chunk_id += 1
            chunks.append({
                "chunk_id": chunk_id,
                "text": piece,
                "metadata": {
                    "source": page_meta.get("source", "unknown"),
                    "page": page_meta.get("page", 1),
                    "chunk_index": idx + 1,
                    "char_count": len(piece)
                }
            })

    return chunks
