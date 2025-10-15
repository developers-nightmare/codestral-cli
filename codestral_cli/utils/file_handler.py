"""
Advanced file handling utilities with memory mapping and sliding window support
"""

import os
import mmap
import hashlib
from pathlib import Path
from typing import Optional, List, Dict, Any, Generator, Tuple
import numpy as np
from datetime import datetime
import json

try:
    import numpy as np
    from gensim.models import Word2Vec
    from gensim.utils import simple_preprocess
    from gensim.models.doc2vec import Doc2Vec, TaggedDocument
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import pickle
    VECTOR_SUPPORT = True
except ImportError:
    VECTOR_SUPPORT = False


class AdvancedFileHandler:
    """Advanced file handler with memory mapping and vector-based memory system"""
    
    def __init__(self, 
                 chunk_size: int = 8192,
                 overlap_size: int = 512,
                 max_context_tokens: int = 8000,
                 enable_vector_memory: bool = True):
        """
        Initialize advanced file handler
        
        Args:
            chunk_size: Size of chunks for sliding window
            overlap_size: Overlap between chunks
            max_context_tokens: Maximum context length for model
            enable_vector_memory: Enable vector-based memory system
        """
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
        self.max_context_tokens = max_context_tokens
        self.enable_vector_memory = enable_vector_memory and VECTOR_SUPPORT
        
        # Initialize vector memory system
        if self.enable_vector_memory:
            try:
                # Use TF-IDF + simple in-memory storage instead of ChromaDB
                self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
                self.documents = []  # Store documents
                self.document_vectors = None  # Store TF-IDF vectors
                self.document_metadata = []  # Store metadata
                self._init_vector_system()
            except Exception as e:
                print(f"Warning: Vector memory system disabled: {e}")
                self.enable_vector_memory = False
    
    def _init_vector_system(self):
        """Initialize simple vector system using TF-IDF"""
        # Create empty vectorizer - will be fitted when documents are added
        self.documents = []
        self.document_vectors = None
        self.document_metadata = []

    LANGUAGE_MAP = {
        ".py": "Python",
        ".js": "JavaScript",
        ".mjs": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".cpp": "C++",
        ".cxx": "C++",
        ".cc": "C++",
        ".c": "C",
        ".h": "C",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".php": "PHP",
        ".rb": "Ruby",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".kts": "Kotlin",
        ".scala": "Scala",
        ".html": "HTML",
        ".htm": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sass": "Sass",
        ".sql": "SQL",
        ".sh": "Shell",
        ".bash": "Bash",
        ".zsh": "Zsh",
        ".yml": "YAML",
        ".yaml": "YAML",
        ".json": "JSON",
        ".xml": "XML",
        ".md": "Markdown",
        ".markdown": "Markdown",
        ".dockerfile": "Dockerfile",
        ".r": "R",
        ".m": "MATLAB",
        ".pl": "Perl",
        ".lua": "Lua",
        ".dart": "Dart",
        ".elm": "Elm",
        ".ex": "Elixir",
        ".exs": "Elixir",
        ".clj": "Clojure",
        ".cljs": "ClojureScript",
        ".hs": "Haskell",
        ".vim": "Vimscript",
    }

    def read_file_mmap(self, file_path: str) -> Generator[bytes, None, None]:
        """
        Read file using memory mapping for efficient large file handling
        
        Args:
            file_path: Path to the file
            
        Yields:
            Chunks of file content as bytes
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_size = path.stat().st_size
        if file_size == 0:
            return
        
        with open(path, 'rb') as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                offset = 0
                while offset < file_size:
                    chunk_end = min(offset + self.chunk_size, file_size)
                    chunk = mm[offset:chunk_end]
                    yield chunk
                    
                    # Move offset with overlap for sliding window
                    offset += self.chunk_size - self.overlap_size
                    if offset >= file_size:
                        break
    
    def read_file_smart(self, file_path: str, max_size: int = 10_000_000) -> str:
        """
        Smart file reading with memory mapping for large files and sliding window
        
        Args:
            file_path: Path to the file
            max_size: Maximum size for direct read (bytes)
            
        Returns:
            File content optimized for model context
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_size = path.stat().st_size
        
        # For small files, read directly
        if file_size <= max_size:
            return self._read_file_direct(file_path)
        
        # For large files, use sliding window with vector memory
        return self._read_file_with_context(file_path)
    
    def _read_file_direct(self, file_path: str) -> str:
        """Direct file reading for small files"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encodings
            for encoding in ["latin-1", "cp1252", "iso-8859-1"]:
                try:
                    with open(file_path, "r", encoding=encoding) as f:
                        return f.read()
                except UnicodeDecodeError:
                    continue
            
            raise UnicodeDecodeError(
                "utf-8", b"", 0, 1, "Could not decode file with any common encoding"
            )
    
    def _read_file_with_context(self, file_path: str) -> str:
        """
        Read large file with sliding window and vector-based context retrieval
        """
        chunks = []
        chunk_metadata = []
        
        # Read file in chunks using memory mapping
        for i, chunk_bytes in enumerate(self.read_file_mmap(file_path)):
            try:
                chunk_text = chunk_bytes.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    chunk_text = chunk_bytes.decode('latin-1')
                except:
                    continue  # Skip problematic chunks
            
            chunks.append(chunk_text)
            chunk_metadata.append({
                'chunk_id': i,
                'file_path': file_path,
                'start_offset': i * (self.chunk_size - self.overlap_size),
                'text': chunk_text[:200] + "..." if len(chunk_text) > 200 else chunk_text
            })
        
        # Store in vector memory if enabled
        if self.enable_vector_memory and chunks:
            self._store_chunks_in_vector_memory(file_path, chunks, chunk_metadata)
        
        # Return optimized context using sliding window
        return self._create_sliding_window_context(chunks, file_path)
    
    def _store_chunks_in_vector_memory(self, file_path: str, chunks: List[str], metadata: List[Dict]):
        """Store file chunks in vector database for retrieval"""
        try:
            # Create unique IDs for chunks
            chunk_ids = [f"{file_path}_{i}" for i in range(len(chunks))]
            
            # Generate embeddings
            embeddings = self.embedder.encode(chunks).tolist()
            
            # Store in ChromaDB
            self.collection.add(
                ids=chunk_ids,
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadata
            )
        except Exception as e:
            print(f"Warning: Failed to store chunks in vector memory: {e}")
    
    def _create_sliding_window_context(self, chunks: List[str], file_path: str) -> str:
        """
        Create optimized context using sliding window technique
        """
        if not chunks:
            return ""
        
        # Estimate tokens (rough: 1 token ≈ 4 characters)
        estimated_tokens_per_chunk = len(chunks[0]) // 4 if chunks else 0
        max_chunks = max(1, self.max_context_tokens // estimated_tokens_per_chunk) if estimated_tokens_per_chunk > 0 else len(chunks)
        
        # Take beginning, middle, and end chunks for better context
        if len(chunks) <= max_chunks:
            selected_chunks = chunks
        else:
            # Smart selection: beginning, middle, end
            third = len(chunks) // 3
            selected_chunks = (
                chunks[:third//2] +  # Beginning
                chunks[third:third + third//2] +  # Middle
                chunks[-third//2:]  # End
            )
            
            # Ensure we don't exceed max_chunks
            if len(selected_chunks) > max_chunks:
                selected_chunks = selected_chunks[:max_chunks]
        
        # Create context with metadata
        context_parts = [
            f"=== File: {file_path} ===",
            f"Total chunks: {len(chunks)}, Selected: {len(selected_chunks)}",
            f"File size: {sum(len(chunk) for chunk in chunks)} characters",
            "=== Content ==="
        ]
        
        for i, chunk in enumerate(selected_chunks):
            context_parts.append(f"\n--- Chunk {i+1} ---")
            context_parts.append(chunk.strip())
        
        return "\n".join(context_parts)
    
    def search_similar_content(self, query: str, file_path: str = None, top_k: int = 5) -> List[Dict]:
        """
        Search for similar content using vector embeddings
        
        Args:
            query: Search query
            file_path: Optional file path filter
            top_k: Number of results to return
            
        Returns:
            List of similar chunks with metadata
        """
        if not self.enable_vector_memory:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedder.encode([query]).tolist()[0]
            
            # Search in vector database
            where_filter = {"file_path": file_path} if file_path else None
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_filter
            )
            
            return [
                {
                    'id': results['ids'][0][i],
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else 0
                }
                for i in range(len(results['ids'][0]))
            ]
            
        except Exception as e:
            print(f"Warning: Vector search failed: {e}")
            return []
    
    def get_contextual_file_content(self, file_path: str, query: str = None) -> str:
        """
        Get file content optimized for context with optional query-based retrieval
        
        Args:
            file_path: Path to the file
            query: Optional query to find relevant sections
            
        Returns:
            Optimized file content for model context
        """
        if query and self.enable_vector_memory:
            # Use vector search to find relevant chunks
            similar_chunks = self.search_similar_content(query, file_path)
            if similar_chunks:
                context_parts = [
                    f"=== File: {file_path} (Query: {query}) ===",
                    "=== Relevant Sections ==="
                ]
                
                for chunk in similar_chunks:
                    context_parts.append(f"\n--- Relevance: {1-chunk['distance']:.2f} ---")
                    context_parts.append(chunk['text'])
                
                return "\n".join(context_parts)
        
        # Fallback to smart reading
        return self.read_file_smart(file_path)

    @staticmethod
    def detect_language(file_path: str) -> str:
        """
        Detect programming language from file extension

        Args:
            file_path: Path to the file

        Returns:
            Language name or 'Text' if unknown
        """
        path = Path(file_path)
        ext = path.suffix.lower()

        # Special handling for files without extensions
        if not ext:
            name = path.name.lower()
            if name in ["dockerfile", "makefile", "rakefile"]:
                return name.capitalize()
            elif name.startswith("."):
                # Hidden config files
                return "Config"

# Legacy FileHandler class for backward compatibility
class FileHandler(AdvancedFileHandler):
    """Legacy file handler - delegates to AdvancedFileHandler"""
    
    def __init__(self):
        super().__init__()
    
    @staticmethod
    def read_file(file_path: str, max_size: int = 100000) -> str:
        """Legacy method - use smart reading instead"""
        handler = AdvancedFileHandler()
        return handler.read_file_smart(file_path, max_size)
    
    @staticmethod
    def detect_language(file_path: str) -> str:
        """
        Detect programming language from file extension
        
        Args:
            file_path: Path to the file
            
        Returns:
            Language name or 'Text' if unknown
        """
        path = Path(file_path)
        ext = path.suffix.lower()

        # Special handling for files without extensions
        if not ext:
            name = path.name.lower()
            if name in ["dockerfile", "makefile", "rakefile"]:
                return name.capitalize()
            elif name.startswith("."):
                # Hidden config files
                return "Config"

        return AdvancedFileHandler.LANGUAGE_MAP.get(ext, "Text")

    @staticmethod
    def is_text_file(file_path: str) -> bool:
        """
        Check if file appears to be a text file

        Args:
            file_path: Path to the file

        Returns:
            True if file appears to be text
        """
        try:
            with open(file_path, "rb") as f:
                chunk = f.read(1024)

                # Check for null bytes (binary indicator)
                if b"\0" in chunk:
                    return False

                # Try to decode as UTF-8
                try:
                    chunk.decode("utf-8")
                    return True
                except UnicodeDecodeError:
                    pass

                # Check for common text file patterns
                text_chars = sum(1 for b in chunk if 32 <= b <= 126 or b in [9, 10, 13])
                return (text_chars / len(chunk)) > 0.7 if chunk else True

        except Exception:
            return False

    @staticmethod
    def get_file_info(file_path: str) -> dict:
        """
        Get comprehensive file information

        Args:
            file_path: Path to the file

        Returns:
            Dictionary with file information
        """
        path = Path(file_path)

        if not path.exists():
            return {"error": "File not found"}

        stat = path.stat()

        return {
            "name": path.name,
            "extension": path.suffix,
            "language": FileHandler.detect_language(file_path),
            "size": stat.st_size,
            "size_human": FileHandler._format_size(stat.st_size),
            "is_text": FileHandler.is_text_file(file_path),
            "lines": (
                FileHandler._count_lines(file_path)
                if FileHandler.is_text_file(file_path)
                else None
            ),
            "modified": stat.st_mtime,
        }

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """Format file size in human readable format"""
        size_float = float(size_bytes)
        for unit in ["B", "KB", "MB", "GB"]:
            if size_float < 1024:
                return f"{size_float:.1f} {unit}"
            size_float /= 1024
        return f"{size_float:.1f} TB"

    @staticmethod
    def _count_lines(file_path: str) -> Optional[int]:
        """Count lines in a text file"""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return sum(1 for _ in f)
        except Exception:
            return None


# Add the LANGUAGE_MAP to AdvancedFileHandler as a class attribute
AdvancedFileHandler.LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".cpp": "C++",
    ".cxx": "C++",
    ".cc": "C++",
    ".c": "C",
    ".h": "C",
    ".cs": "C#",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".scala": "Scala",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "Sass",
    ".sql": "SQL",
    ".sh": "Shell",
    ".bash": "Bash",
    ".zsh": "Zsh",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".json": "JSON",
    ".xml": "XML",
    ".md": "Markdown",
    ".markdown": "Markdown",
    ".dockerfile": "Dockerfile",
    ".r": "R",
    ".m": "MATLAB",
    ".pl": "Perl",
    ".lua": "Lua",
    ".dart": "Dart",
    ".elm": "Elm",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".clj": "Clojure",
    ".cljs": "ClojureScript",
    ".hs": "Haskell",
    ".vim": "Vimscript",
}

# Add static methods to AdvancedFileHandler
def _detect_language_static(file_path: str) -> str:
    """Static method for language detection"""
    return FileHandler.detect_language(file_path)

def _get_file_info_static(file_path: str) -> dict:
    """Static method for file info"""
    return FileHandler.get_file_info(file_path)

# Bind static methods
AdvancedFileHandler.detect_language = staticmethod(_detect_language_static)
AdvancedFileHandler.get_file_info = staticmethod(_get_file_info_static)
