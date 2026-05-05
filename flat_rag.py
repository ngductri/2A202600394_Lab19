# flat_rag.py
import re
import numpy as np
from sentence_transformers import SentenceTransformer
from utils import print_step

# Khởi tạo model embedding một lần duy nhất
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

def chunk_articles(file_path, chunk_size=500):
    """Chia văn bản thành các chunk nhỏ hơn cho Flat RAG"""
    print("[1/3] Reading and chunking corpus for Flat RAG...")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Tách theo Article trước
    articles = re.split(r"## Article \d+:", content)
    articles = [a.strip() for a in articles if a.strip()]
    
    # Chia mỗi article thành các chunk nhỏ hơn theo câu
    chunks = []
    for article in articles:
        lines = article.split("\n")
        title = lines[0].strip()
        body = " ".join(lines[1:]).strip() if len(lines) > 1 else lines[0]
        
        sentences = re.split(r'(?<=[.!?])\s+', body)
        current_chunk = f"[{title}] "
        for sent in sentences:
            if len(current_chunk) + len(sent) > chunk_size:
                chunks.append(current_chunk.strip())
                current_chunk = f"[{title}] {sent} "
            else:
                current_chunk += sent + " "
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
    
    print(f"    - Created {len(chunks)} chunks (avg ~{chunk_size} chars each)")
    return chunks


def build_embeddings(chunks):
    """Tạo embeddings cho tất cả chunks bằng SentenceTransformer"""
    print("[2/3] Generating embeddings with SentenceTransformer (all-MiniLM-L6-v2)...")
    chunk_embeddings = embedding_model.encode(chunks, show_progress_bar=True)
    print(f"    - Generated {len(chunk_embeddings)} embeddings successfully")
    return chunk_embeddings


def retrieve_relevant_chunks(query, chunks, chunk_embeddings, top_k=3):
    """Tìm các chunk liên quan nhất bằng cosine similarity"""
    query_embedding = embedding_model.encode([query])[0]
    
    # Cosine similarity
    similarities = []
    for emb in chunk_embeddings:
        q = np.array(query_embedding)
        d = np.array(emb)
        sim = np.dot(q, d) / (np.linalg.norm(q) * np.linalg.norm(d))
        similarities.append(sim)
    
    top_indices = np.argsort(similarities)[-top_k:][::-1]
    
    retrieved = []
    for idx in top_indices:
        retrieved.append({
            "chunk": chunks[idx],
            "score": float(similarities[idx])
        })
    
    return retrieved


def flat_rag_query(model, query, chunks, chunk_embeddings):
    """Thực hiện Flat RAG query: Retrieve -> Generate"""
    print(f"\n[Flat RAG] Query: '{query}'")
    
    # 1. Retrieve
    print("    [1/2] Retrieving relevant chunks...")
    retrieved = retrieve_relevant_chunks(query, chunks, chunk_embeddings, top_k=3)
    
    for i, r in enumerate(retrieved):
        print(f"        - Chunk {i+1} (score: {r['score']:.4f}): {r['chunk'][:80]}...")
    
    # 2. Generate
    print("    [2/2] Generating answer...")
    context = "\n\n".join([r['chunk'] for r in retrieved])
    
    prompt = f"""
    Dựa trên ngữ cảnh dưới đây, hãy trả lời câu hỏi.
    
    Ngữ cảnh:
    {context}
    
    Câu hỏi: {query}
    Trả lời ngắn gọn, tiếng Việt, và chính xác. Chỉ dựa trên ngữ cảnh đã cho.
    """
    
    response = model.generate_content(prompt)
    return response.text, context


def run_flat_rag_pipeline(model, file_path):
    """Chạy toàn bộ pipeline Flat RAG"""
    print_step("FLAT RAG PIPELINE")
    
    chunks = chunk_articles(file_path)
    chunk_embeddings = build_embeddings(chunks)
    
    print("[3/3] Flat RAG ready for querying.")
    return chunks, chunk_embeddings
