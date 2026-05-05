# GraphRAG vs Flat RAG Evaluation Pipeline 🚀

Dự án này thực hiện việc xây dựng, so sánh và đánh giá hiệu năng giữa hai phương pháp RAG (Retrieval-Augmented Generation) hiện đại: **GraphRAG (Tri thức dựa trên đồ thị)** và **Flat RAG (Vector Search truyền thống)** trên tập dữ liệu về các công ty công nghệ (OpenAI, Microsoft, DeepMind, v.v.).

## 📌 Tính năng chính

*   **GraphRAG Engine**:
    *   Trích xuất thực thể và mối quan hệ (Triples) bằng LLM.
    *   Xây dựng Knowledge Graph (Đồ thị tri thức) bằng NetworkX.
    *   Truy vấn dựa trên thuật toán tìm kiếm 2-hop trên đồ thị để trả lời các câu hỏi phức tạp (Multi-hop reasoning).
*   **Flat RAG Engine**:
    *   Sử dụng `SentenceTransformer` (all-MiniLM-L6-v2) để tạo vector embeddings.
    *   Tìm kiếm tương đồng (Cosine Similarity) để lấy các chunk văn bản liên quan nhất.
*   **Hỗ trợ đa Model (LLM Provider)**:
    *   **Gemini**: Hỗ trợ các dòng model của Google (Gemini 1.5 Flash, Pro).
    *   **Ollama**: Hỗ trợ chạy local (Llama3, Qwen, Mistral) hoặc gọi qua Ollama Cloud.
*   **Hệ thống Đánh giá (Benchmark)**:
    *   Bộ câu hỏi chuẩn gồm 20 câu (Simple, Multi-hop, Complex).
    *   So sánh độ chính xác, thời gian phản hồi và phân tích chi phí.
    *   Xuất kết quả ra file `benchmark_results.csv`.
*   **Trực quan hóa (Visualization)**:
    *   Tạo đồ thị tương tác HTML bằng `Pyvis`.
    *   Cho phép xem toàn cảnh mạng lưới quan hệ hoặc xem chi tiết quanh một thực thể cụ thể.

## 🛠 Cài đặt

1.  **Clone dự án và cài đặt thư viện**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Cấu hình môi trường**:
    Tạo file `.env` (hoặc sửa file có sẵn) với nội dung:
    ```env
    # Chọn provider: ollama hoặc gemini
    LLM_PROVIDER=ollama

    # Cấu hình Ollama (Local hoặc Cloud)
    OLLAMA_BASE_URL=http://localhost:11434
    OLLAMA_MODEL=qwen3-vl:4b
    OLLAMA_API_KEY=

    # Cấu hình Gemini (Nếu dùng)
    GEMINI_API_KEY=your_api_key_here
    GEMINI_MODEL=gemini-1.5-flash
    ```

## 🚀 Cách sử dụng

### 1. Chạy đánh giá Benchmark (Khuyên dùng)
Để so sánh chi tiết hiệu năng giữa GraphRAG và Flat RAG:
```bash
python run_benchmark.py
```
Kết quả sẽ được in ra bảng tại terminal và lưu vào file `benchmark_results.csv`.

### 2. Chạy thử nghiệm nhanh (Quick Test)
Chạy pipeline cơ bản với một vài câu hỏi mẫu:
```bash
python main.py
```

### 3. Trực quan hóa đồ thị
Để tạo các file HTML tương tác xem cấu trúc Knowledge Graph:
```bash
python visualize_graph.py
```
Sau khi chạy, hãy mở file `knowledge_graph.html` bằng trình duyệt.

## 📂 Cấu trúc thư mục

*   `main.py`: Entry point cho quy trình test nhanh.
*   `run_benchmark.py`: Script chạy bộ câu hỏi đánh giá 20 câu.
*   `config.py`: Quản lý cấu hình LLM và các tham số hệ thống.
*   `indexing.py`: Logic trích xuất Triple từ văn bản.
*   `graph_manager.py`: Xây dựng và quản lý đồ thị tri thức.
*   `query_engine.py`: Engine thực hiện truy vấn GraphRAG.
*   `flat_rag.py`: Engine thực hiện truy vấn Flat RAG truyền thống.
*   `visualize_graph.py`: Logic tạo file HTML tương tác.
*   `tech_company_corpus.txt`: Dữ liệu đầu vào về các công ty công nghệ.

## 📊 Kết quả đánh giá mẫu
Hệ thống sẽ cung cấp bảng so sánh dựa trên:
*   **Accuracy**: Khả năng trả lời đúng các mối quan hệ ẩn.
*   **Latency**: Thời gian xây dựng và thời gian truy vấn.
*   **Hallucination Check**: Kiểm tra xem Flat RAG có bị "ảo giác" khi thiếu ngữ cảnh liên kết hay không.

---
*Dự án được phát triển trong khuôn khổ bài tập Class Day 19.*
