# run_benchmark.py
"""
Chạy 20 câu hỏi benchmark trên cả Flat RAG và GraphRAG,
xuất bảng so sánh và phân tích chi phí.
"""
import json
import os
import time
import pandas as pd
import config
from utils import print_step
from data_prep import data_preparation
from indexing import extract_triples
from graph_manager import build_graph
from query_engine import graph_rag_query
from flat_rag import run_flat_rag_pipeline, flat_rag_query
from benchmark import BENCHMARK_QUESTIONS


def run_benchmark():
    # === SETUP ===
    print_step("BENCHMARK SETUP")
    print("[*] Initializing LLM...")
    model, model_name = config.get_model()
    print(f"    - Model: {model_name}")

    # === GRAPH RAG SETUP ===
    print_step("GRAPH RAG SETUP")
    chunks = data_preparation(config.CORPUS_PATH)

    if os.path.exists(config.TRIPLES_FILE):
        print(f"[Info] Loading cached triples from {config.TRIPLES_FILE}")
        with open(config.TRIPLES_FILE, "r", encoding="utf-8") as f:
            all_triples = json.load(f)
    else:
        all_triples = extract_triples(model, model_name, chunks)
        with open(config.TRIPLES_FILE, "w", encoding="utf-8") as f:
            json.dump(all_triples, f, ensure_ascii=False, indent=2)

    t0 = time.time()
    G = build_graph(all_triples)
    graph_build_time = time.time() - t0

    # === FLAT RAG SETUP ===
    t0 = time.time()
    flat_chunks, flat_embeddings = run_flat_rag_pipeline(model, config.CORPUS_PATH)
    flat_build_time = time.time() - t0

    # === RUN BENCHMARK ===
    print_step(f"RUNNING 20 BENCHMARK QUESTIONS")
    results = []

    for item in BENCHMARK_QUESTIONS:
        q = item["question"]
        qtype = item["type"]
        qid = item["id"]
        gt = item["ground_truth"]

        print(f"\n{'─'*50}")
        print(f"[Q{qid}] ({qtype}) {q}")
        print(f"{'─'*50}")

        # --- GraphRAG ---
        t0 = time.time()
        try:
            graph_answer = graph_rag_query(model, model_name, G, q)
        except Exception as e:
            graph_answer = f"Error: {e}"
        graph_time = time.time() - t0

        # --- Flat RAG ---
        t0 = time.time()
        try:
            flat_answer, flat_context = flat_rag_query(model, q, flat_chunks, flat_embeddings)
        except Exception as e:
            flat_answer = f"Error: {e}"
        flat_time = time.time() - t0

        print(f"  GraphRAG ({graph_time:.1f}s): {graph_answer[:120]}...")
        print(f"  Flat RAG ({flat_time:.1f}s): {flat_answer[:120]}...")

        results.append({
            "ID": qid,
            "Type": qtype,
            "Question": q,
            "Ground Truth": gt,
            "GraphRAG Answer": graph_answer,
            "Flat RAG Answer": flat_answer,
            "GraphRAG Time (s)": round(graph_time, 2),
            "Flat RAG Time (s)": round(flat_time, 2),
        })

    # === TẠO BẢNG SO SÁNH ===
    print_step("BẢNG SO SÁNH KẾT QUẢ")
    df = pd.DataFrame(results)

    # In bảng tóm tắt
    summary_cols = ["ID", "Type", "Question", "GraphRAG Answer", "Flat RAG Answer"]
    print(df[summary_cols].to_string(index=False, max_colwidth=60))

    # === PHÂN TÍCH CHI PHÍ ===
    print_step("PHÂN TÍCH CHI PHÍ (COST ANALYSIS)")

    total_graph_time = sum(r["GraphRAG Time (s)"] for r in results)
    total_flat_time = sum(r["Flat RAG Time (s)"] for r in results)
    avg_graph_time = total_graph_time / len(results)
    avg_flat_time = total_flat_time / len(results)

    print(f"{'Metric':<35} {'GraphRAG':>15} {'Flat RAG':>15}")
    print(f"{'─'*65}")
    print(f"{'Thời gian xây dựng hệ thống (s)':<35} {graph_build_time:>15.2f} {flat_build_time:>15.2f}")
    print(f"{'Tổng thời gian truy vấn 20 câu (s)':<35} {total_graph_time:>15.2f} {total_flat_time:>15.2f}")
    print(f"{'Thời gian trung bình/câu (s)':<35} {avg_graph_time:>15.2f} {avg_flat_time:>15.2f}")
    print(f"{'Số nodes trong đồ thị':<35} {G.number_of_nodes():>15} {'N/A':>15}")
    print(f"{'Số edges trong đồ thị':<35} {G.number_of_edges():>15} {'N/A':>15}")
    print(f"{'Số chunks':<35} {'N/A':>15} {len(flat_chunks):>15}")
    print(f"{'Số triples':<35} {len(all_triples):>15} {'N/A':>15}")

    # === LƯU KẾT QUẢ ===
    output_file = "benchmark_results.csv"
    df.to_csv(output_file, index=False, encoding="utf-8-sig")
    print(f"\n[*] Kết quả đã lưu vào: {output_file}")

    # === PHÂN TÍCH ẢO GIÁC ===
    print_step("PHÂN TÍCH: FLAT RAG ẢO GIÁC vs GRAPHRAG ĐÚNG")
    print("(Các trường hợp Flat RAG có thể cho kết quả sai hoặc thiếu thông tin)\n")

    for r in results:
        if r["Type"] in ["multi-hop", "complex-multi-hop"]:
            print(f"[Q{r['ID']}] {r['Question']}")
            print(f"  Ground Truth: {r['Ground Truth'][:100]}...")
            print(f"  GraphRAG    : {r['GraphRAG Answer'][:100]}...")
            print(f"  Flat RAG    : {r['Flat RAG Answer'][:100]}...")
            print()


if __name__ == "__main__":
    run_benchmark()
