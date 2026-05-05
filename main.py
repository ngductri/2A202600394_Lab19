# main.py
import json
import os
import config
from utils import print_step
from data_prep import data_preparation
from indexing import extract_triples
from graph_manager import build_graph
from query_engine import graph_rag_query
from flat_rag import run_flat_rag_pipeline, flat_rag_query

def main():
    # Initialize Gemini model from config
    print(f"[*] Initializing Gemini client...")
    try:
        model, model_name = config.get_model()
        print(f"    - Using model: {model_name}")
    except Exception as e:
        print(f"Configuration Error: {e}")
        return
    
    # ========================================
    #  GRAPH RAG PIPELINE
    # ========================================
    
    # PHASE 2: Data Prep
    chunks = data_preparation(config.CORPUS_PATH)
    if not chunks:
        return

    # PHASE 3: Indexing
    if os.path.exists(config.TRIPLES_FILE):
        print(f"\n[Info] Loading cached triples from {config.TRIPLES_FILE}")
        with open(config.TRIPLES_FILE, "r", encoding="utf-8") as f:
            all_triples = json.load(f)
    else:
        all_triples = extract_triples(model, model_name, chunks)
        with open(config.TRIPLES_FILE, "w", encoding="utf-8") as f:
            json.dump(all_triples, f, ensure_ascii=False, indent=2)

    # PHASE 4: Graph Construction
    G = build_graph(all_triples)

    # ========================================
    #  FLAT RAG PIPELINE
    # ========================================
    flat_chunks, flat_embeddings = run_flat_rag_pipeline(model, config.CORPUS_PATH)

    # ========================================
    #  SO SÁNH: GRAPH RAG vs FLAT RAG
    # ========================================
    print_step("SO SÁNH: GRAPH RAG vs FLAT RAG")
    
    eval_data = [
        {
            "question": "Elon Musk có liên quan gì đến OpenAI và xAI?",
            "ground_truth": "Elon Musk là người đồng sáng lập OpenAI vào năm 2015 nhưng đã rời đi. Sau đó, ông thành lập xAI vào năm 2023 để cạnh tranh với OpenAI."
        },
        {
            "question": "Mối quan hệ giữa Microsoft và Mistral AI là gì?",
            "ground_truth": "Microsoft và Mistral AI đã thiết lập quan hệ đối tác chiến lược, đưa các mô hình của Mistral lên nền tảng Azure."
        }
    ]

    comparison_results = []
    for item in eval_data:
        q = item["question"]
        
        # GraphRAG answer
        graph_answer = graph_rag_query(model, model_name, G, q)
        
        # Flat RAG answer
        flat_answer, flat_context = flat_rag_query(model, q, flat_chunks, flat_embeddings)
        
        comparison_results.append({
            "question": q,
            "graph_rag_answer": graph_answer,
            "flat_rag_answer": flat_answer,
            "ground_truth": item["ground_truth"]
        })

    # In bảng so sánh
    print_step("BẢNG SO SÁNH KẾT QUẢ")
    for i, r in enumerate(comparison_results):
        print(f"{'='*60}")
        print(f"Câu hỏi {i+1}: {r['question']}")
        print(f"{'='*60}")
        print(f"Ground Truth : {r['ground_truth']}")
        print(f"{'─'*60}")
        print(f"GraphRAG     : {r['graph_rag_answer']}")
        print(f"{'─'*60}")
        print(f"Flat RAG     : {r['flat_rag_answer']}")
        print()

if __name__ == "__main__":
    main()
