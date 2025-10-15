"""
Hybrid Memory Management System
Combines sliding window with vector-based memory for handling large contexts
"""

import json
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path

try:
    import numpy as np
    from gensim.models import Word2Vec, Doc2Vec, TfidfModel
    from gensim.utils import simple_preprocess
    from gensim.models.doc2vec import TaggedDocument
    from gensim.corpora import Dictionary
    from gensim import similarities
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import pickle
    import tempfile
    VECTOR_SUPPORT = True
except ImportError:
    VECTOR_SUPPORT = False


class HybridMemoryManager:
    """
    Advanced memory manager combining sliding window and vector-based retrieval
    for handling large contexts within model token limits
    """
    
    def __init__(self, 
                 max_context_tokens: int = 8000,
                 sliding_window_size: int = 10,
                 vector_memory_size: int = 100,
                 relevance_threshold: float = 0.7):
        """
        Initialize hybrid memory manager
        
        Args:
            max_context_tokens: Maximum tokens for model context
            sliding_window_size: Number of recent messages to keep
            vector_memory_size: Maximum number of chunks in vector memory
            relevance_threshold: Minimum relevance score for vector retrieval
        """
        self.max_context_tokens = max_context_tokens
        self.sliding_window_size = sliding_window_size
        self.vector_memory_size = vector_memory_size
        self.relevance_threshold = relevance_threshold
        
        # Recent conversation (sliding window)
        self.recent_messages: List[Dict[str, Any]] = []
        
        # Vector-based long-term memory with Gensim
        self.enable_vector_memory = VECTOR_SUPPORT
        if self.enable_vector_memory:
            try:
                # Initialize Gensim-based vector system
                self.dictionary = Dictionary()
                self.tfidf_model = None
                self.similarity_index = None
                
                # Document storage
                self.documents = []  # Raw documents
                self.processed_docs = []  # Processed documents 
                self.doc_metadata = []  # Metadata for each document
                
                # TF-IDF vectorizer for quick similarity
                self.tfidf_vectorizer = TfidfVectorizer(
                    max_features=5000, 
                    stop_words='english',
                    ngram_range=(1, 2),
                    min_df=1,
                    max_df=0.95
                )
                self.tfidf_matrix = None
                
                self._init_memory_collections()
            except Exception as e:
                print(f"Warning: Vector memory disabled: {e}")
                self.enable_vector_memory = False
        
        # Memory statistics
        self.stats = {
            'total_messages': 0,
            'vector_retrievals': 0,
            'context_compressions': 0,
            'memory_usage_mb': 0
        }
    
    def _init_memory_collections(self):
        """Initialize Gensim-based memory collections"""
        try:
            # Memory collections as simple lists with metadata
            self.conversation_docs = []
            self.code_docs = []  
            self.file_docs = []
            
            # Initialize models as None - will be trained when data is added
            self.conversation_tfidf = None
            self.code_tfidf = None
            self.file_tfidf = None
            
        except Exception as e:
            print(f"Warning: Failed to initialize memory collections: {e}")
            self.enable_vector_memory = False
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None):
        """
        Add a message to memory system
        
        Args:
            role: Message role (user/assistant/system)
            content: Message content
            metadata: Optional metadata (file_path, tool_calls, etc.)
        """
        # Validate user messages before adding to memory
        if role == "user":
            if not content or not content.strip():
                # Skip empty user messages
                return
            
            # Skip messages that contain only punctuation/whitespace
            cleaned_content = content.strip()
            if not any(c.isalnum() for c in cleaned_content):
                # Skip punctuation-only messages
                return
        
        timestamp = datetime.now().isoformat()
        message = {
            'role': role,
            'content': content,
            'timestamp': timestamp,
            'metadata': metadata or {}
        }
        
        # Add to sliding window
        self.recent_messages.append(message)
        
        # Maintain sliding window size
        if len(self.recent_messages) > self.sliding_window_size:
            # Move old message to vector memory before removing
            old_message = self.recent_messages.pop(0)
            if self.enable_vector_memory and len(old_message['content']) > 50:
                self._store_in_vector_memory(old_message)
        
        self.stats['total_messages'] += 1
    
    def _store_in_vector_memory(self, message: Dict[str, Any]):
        """Store message in appropriate Gensim-based vector memory collection"""
        if not self.enable_vector_memory:
            return
        
        try:
            content = message['content']
            role = message['role']
            metadata = message.get('metadata', {})
            
            # Preprocess text for Gensim
            processed_content = simple_preprocess(content, deacc=True, min_len=3)
            if len(processed_content) < 3:  # Skip very short content
                return
            
            doc_data = {
                'content': content,
                'processed': processed_content,
                'role': role,
                'timestamp': message['timestamp'],
                'metadata': metadata
            }
            
            # Determine appropriate collection and store
            if metadata.get('file_path') or 'file' in content.lower():
                self.file_docs.append(doc_data)
                memory_type = 'file'
            elif any(lang in content.lower() for lang in ['python', 'javascript', 'code', 'function', 'class', 'def ', 'import', 'const', 'var']):
                self.code_docs.append(doc_data)
                memory_type = 'code'
            else:
                self.conversation_docs.append(doc_data)
                memory_type = 'conversation'
            
            # Rebuild TF-IDF models periodically (every 10 documents)
            total_docs = len(self.conversation_docs) + len(self.code_docs) + len(self.file_docs)
            if total_docs % 10 == 0:
                self._rebuild_tfidf_models()
            
            # Maintain memory size limits
            self._maintain_vector_memory_size()
            
        except Exception as e:
            print(f"Warning: Failed to store in vector memory: {e}")
    
    def _rebuild_tfidf_models(self):
        """Rebuild TF-IDF models for all collections"""
        try:
            # Rebuild conversation model
            if self.conversation_docs:
                conv_texts = [' '.join(doc['processed']) for doc in self.conversation_docs]
                self.conversation_tfidf = TfidfVectorizer(max_features=1000).fit(conv_texts)
            
            # Rebuild code model  
            if self.code_docs:
                code_texts = [' '.join(doc['processed']) for doc in self.code_docs]
                self.code_tfidf = TfidfVectorizer(max_features=1000).fit(code_texts)
                
            # Rebuild file model
            if self.file_docs:
                file_texts = [' '.join(doc['processed']) for doc in self.file_docs]
                self.file_tfidf = TfidfVectorizer(max_features=1000).fit(file_texts)
                
        except Exception as e:
            print(f"Warning: Failed to rebuild TF-IDF models: {e}")
    
    def _maintain_vector_memory_size(self):
        """Maintain vector memory collection sizes"""
        try:
            max_per_collection = self.vector_memory_size // 3
            
            # Trim conversation docs (keep most recent)
            if len(self.conversation_docs) > max_per_collection:
                self.conversation_docs = self.conversation_docs[-max_per_collection:]
                
            # Trim code docs (keep most recent)
            if len(self.code_docs) > max_per_collection:
                self.code_docs = self.code_docs[-max_per_collection:]
                
            # Trim file docs (keep most recent)
            if len(self.file_docs) > max_per_collection:
                self.file_docs = self.file_docs[-max_per_collection:]
                
        except Exception as e:
            print(f"Warning: Failed to maintain vector memory size: {e}")
    
    def get_relevant_context(self, query: str, max_tokens: int = None) -> List[Dict[str, Any]]:
        """
        Get relevant context using hybrid sliding window + Gensim vector search
        
        Args:
            query: Query to find relevant context for
            max_tokens: Maximum tokens for context (uses default if None)
            
        Returns:
            List of relevant messages/chunks with maximum context power
        """
        max_tokens = max_tokens or (self.max_context_tokens // 2)
        
        context = []
        current_tokens = 0
        
        # 1. ALWAYS include recent messages (sliding window - highest priority)
        recent_weight = 0.6  # 60% of context for recent messages
        recent_token_budget = int(max_tokens * recent_weight)
        
        for message in reversed(self.recent_messages):
            message_tokens = self._estimate_tokens(message['content'])
            if current_tokens + message_tokens <= recent_token_budget:
                context.insert(0, {
                    **message,
                    'source': 'sliding_window',
                    'relevance': 1.0,  # Recent messages have max relevance
                    'tokens': message_tokens
                })
                current_tokens += message_tokens
            else:
                break
        
        # 2. Add relevant context from vector memory (Gensim-based)
        remaining_tokens = max_tokens - current_tokens
        if remaining_tokens > 100 and self.enable_vector_memory:
            vector_memories = self._search_vector_memory_gensim(query, remaining_tokens)
            
            # Merge and deduplicate
            for memory in vector_memories:
                memory_tokens = memory.get('tokens', self._estimate_tokens(memory['content']))
                if current_tokens + memory_tokens <= max_tokens:
                    # Check for duplicates (avoid adding same content)
                    content_hash = hash(memory['content'][:100])
                    if not any(hash(ctx['content'][:100]) == content_hash for ctx in context):
                        context.append(memory)
                        current_tokens += memory_tokens
                        self.stats['vector_retrievals'] += 1
        
        # 3. SMART CONTEXT EXPANSION - if we still have token budget, get more relevant content
        if current_tokens < max_tokens * 0.8:  # If using less than 80%, try to fill up
            expanded_memories = self._expand_context_intelligently(query, max_tokens - current_tokens, context)
            context.extend(expanded_memories)
        
        # 4. Sort by relevance and recency (hybrid scoring)
        context.sort(key=lambda x: (
            x.get('relevance', 0.5) * 0.7 +  # 70% relevance weight
            (1.0 if x.get('source') == 'sliding_window' else 0.3) * 0.3  # 30% recency weight
        ), reverse=True)
        
        return context
    
    def _search_vector_memory_gensim(self, query: str, max_tokens: int) -> List[Dict[str, Any]]:
        """Advanced Gensim-based vector search across all memory types"""
        if not self.enable_vector_memory:
            return []
        
        try:
            relevant_content = []
            current_tokens = 0
            
            # Process query
            processed_query = simple_preprocess(query, deacc=True, min_len=3)
            if not processed_query:
                return []
            
            query_text = ' '.join(processed_query)
            
            # Search in all document collections with different weights
            collections = [
                (self.conversation_docs, self.conversation_tfidf, 'conversation', 0.8),
                (self.code_docs, self.code_tfidf, 'code', 1.0),  # Higher weight for code
                (self.file_docs, self.file_tfidf, 'file', 0.9)
            ]
            
            for docs, tfidf_model, memory_type, weight in collections:
                if not docs or not tfidf_model:
                    continue
                    
                try:
                    # Get document texts for similarity calculation
                    doc_texts = [' '.join(doc['processed']) for doc in docs]
                    
                    # Transform query and documents
                    query_vec = tfidf_model.transform([query_text])
                    doc_vecs = tfidf_model.transform(doc_texts)
                    
                    # Calculate cosine similarity
                    similarities = cosine_similarity(query_vec, doc_vecs).flatten()
                    
                    # Get top results with minimum threshold
                    min_similarity = 0.1
                    for i, similarity in enumerate(similarities):
                        if similarity >= min_similarity and current_tokens < max_tokens:
                            doc = docs[i]
                            doc_tokens = self._estimate_tokens(doc['content'])
                            
                            if current_tokens + doc_tokens <= max_tokens:
                                relevant_content.append({
                                    'role': doc.get('role', 'system'),
                                    'content': doc['content'],
                                    'metadata': {
                                        **doc.get('metadata', {}),
                                        'memory_type': memory_type,
                                        'relevance': similarity * weight,  # Apply type weight
                                        'retrieved_from': 'gensim_vector_memory',
                                        'similarity_score': similarity
                                    },
                                    'source': 'vector_memory',
                                    'relevance': similarity * weight,
                                    'tokens': doc_tokens
                                })
                                current_tokens += doc_tokens
                                
                except Exception as e:
                    print(f"Warning: Failed to search {memory_type} memory: {e}")
                    continue
            
            # Sort by relevance score
            relevant_content.sort(key=lambda x: x.get('relevance', 0), reverse=True)
            return relevant_content[:10]  # Top 10 results
            
        except Exception as e:
            print(f"Warning: Gensim vector memory search failed: {e}")
            return []
    
    def _expand_context_intelligently(self, query: str, remaining_tokens: int, existing_context: List[Dict]) -> List[Dict[str, Any]]:
        """Intelligently expand context to use remaining token budget"""
        if not self.enable_vector_memory or remaining_tokens < 100:
            return []
        
        try:
            # Extract key terms from query for expansion
            query_terms = simple_preprocess(query, deacc=True)
            
            # Look for related content using broader search terms
            expanded_content = []
            used_tokens = 0
            
            # Search with individual query terms
            for term in query_terms[:3]:  # Top 3 terms
                if used_tokens >= remaining_tokens:
                    break
                    
                term_results = self._search_vector_memory_gensim(
                    term, 
                    min(remaining_tokens - used_tokens, remaining_tokens // 3)
                )
                
                for result in term_results:
                    # Avoid duplicates
                    content_hash = hash(result['content'][:100])
                    if not any(hash(ctx['content'][:100]) == content_hash for ctx in existing_context + expanded_content):
                        result_tokens = result.get('tokens', self._estimate_tokens(result['content']))
                        if used_tokens + result_tokens <= remaining_tokens:
                            result['relevance'] *= 0.7  # Lower relevance for expanded content
                            expanded_content.append(result)
                            used_tokens += result_tokens
            
            return expanded_content
            
        except Exception as e:
            print(f"Warning: Context expansion failed: {e}")
            return []
    
    def _estimate_tokens(self, text: str) -> int:
        """Rough estimation of tokens (1 token ≈ 4 characters for English)"""
        return len(text) // 4
    
    def compress_context(self, messages: List[Dict[str, Any]], target_tokens: int) -> List[Dict[str, Any]]:
        """
        Compress context to fit within token limit using smart truncation
        
        Args:
            messages: List of messages to compress
            target_tokens: Target token count
            
        Returns:
            Compressed messages list
        """
        if not messages:
            return []
        
        self.stats['context_compressions'] += 1
        
        # Calculate current token count
        current_tokens = sum(self._estimate_tokens(msg['content']) for msg in messages)
        
        if current_tokens <= target_tokens:
            return messages  # No compression needed
        
        compressed_messages = []
        running_tokens = 0
        
        # Prioritize recent messages and high-relevance content
        prioritized_messages = sorted(
            messages,
            key=lambda x: (
                x['metadata'].get('relevance', 0.5),  # Relevance score
                x['metadata'].get('timestamp', ''),   # Recency
                1 if x['role'] == 'user' else 0.5    # User messages priority
            ),
            reverse=True
        )
        
        for message in prioritized_messages:
            message_tokens = self._estimate_tokens(message['content'])
            
            if running_tokens + message_tokens <= target_tokens:
                compressed_messages.append(message)
                running_tokens += message_tokens
            else:
                # Try to fit a truncated version
                remaining_tokens = target_tokens - running_tokens
                if remaining_tokens > 50:  # Minimum meaningful content
                    truncated_content = self._truncate_content(
                        message['content'], 
                        remaining_tokens
                    )
                    if truncated_content:
                        truncated_message = message.copy()
                        truncated_message['content'] = truncated_content
                        truncated_message['metadata'] = {
                            **message.get('metadata', {}),
                            'truncated': True
                        }
                        compressed_messages.append(truncated_message)
                break
        
        # Sort by timestamp to maintain conversation order
        compressed_messages.sort(
            key=lambda x: x['metadata'].get('timestamp', '')
        )
        
        return compressed_messages
    
    def _truncate_content(self, content: str, max_tokens: int) -> str:
        """Intelligently truncate content to fit token limit"""
        max_chars = max_tokens * 4  # Rough conversion
        
        if len(content) <= max_chars:
            return content
        
        # Try to truncate at sentence boundaries
        sentences = content.split('. ')
        if len(sentences) > 1:
            truncated = ""
            for sentence in sentences:
                if len(truncated + sentence + ". ") <= max_chars - 10:  # Leave space for "..."
                    truncated += sentence + ". "
                else:
                    break
            if truncated:
                return truncated.rstrip() + "..."
        
        # Fallback: simple truncation
        return content[:max_chars-3] + "..."
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get comprehensive memory usage statistics"""
        stats = self.stats.copy()
        stats.update({
            'recent_messages_count': len(self.recent_messages),
            'vector_memory_enabled': self.enable_vector_memory,
            'sliding_window_size': self.sliding_window_size,
            'max_context_tokens': self.max_context_tokens,
            'memory_system': 'Hybrid (Sliding Window + Gensim TF-IDF)'
        })
        
        if self.enable_vector_memory:
            stats.update({
                'conversation_docs_count': len(self.conversation_docs),
                'code_docs_count': len(self.code_docs),
                'file_docs_count': len(self.file_docs),
                'total_vector_docs': len(self.conversation_docs) + len(self.code_docs) + len(self.file_docs),
                'tfidf_models_trained': {
                    'conversation': self.conversation_tfidf is not None,
                    'code': self.code_tfidf is not None,
                    'file': self.file_tfidf is not None
                },
                'vector_engine': 'Gensim + scikit-learn TF-IDF'
            })
        
        return stats
    
    def clear_memory(self, memory_type: str = 'all'):
        """
        Clear memory by type
        
        Args:
            memory_type: 'recent', 'vector', or 'all'
        """
        if memory_type in ['recent', 'all']:
            self.recent_messages.clear()
        
        if memory_type in ['vector', 'all'] and self.enable_vector_memory:
            try:
                # Clear Gensim-based collections
                self.conversation_docs.clear()
                self.code_docs.clear()
                self.file_docs.clear()
                
                # Reset TF-IDF models
                self.conversation_tfidf = None
                self.code_tfidf = None
                self.file_tfidf = None
                
            except Exception as e:
                print(f"Warning: Failed to clear vector memory: {e}")
        
        # Reset stats
        if memory_type == 'all':
            self.stats = {key: 0 for key in self.stats.keys()}
    
    def export_memory(self, file_path: str):
        """Export memory to file for backup/analysis"""
        try:
            memory_data = {
                'recent_messages': self.recent_messages,
                'stats': self.get_memory_stats(),
                'config': {
                    'max_context_tokens': self.max_context_tokens,
                    'sliding_window_size': self.sliding_window_size,
                    'vector_memory_size': self.vector_memory_size,
                    'relevance_threshold': self.relevance_threshold
                },
                'export_timestamp': datetime.now().isoformat()
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            raise Exception(f"Failed to export memory: {e}")
    
    def import_memory(self, file_path: str):
        """Import memory from file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                memory_data = json.load(f)
            
            # Import recent messages
            if 'recent_messages' in memory_data:
                self.recent_messages = memory_data['recent_messages']
            
            # Import stats
            if 'stats' in memory_data:
                self.stats.update(memory_data['stats'])
                
        except Exception as e:
            raise Exception(f"Failed to import memory: {e}")