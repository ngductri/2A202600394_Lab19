# Tài liệu Kỹ thuật: Hệ thống GraphRAG cho Tech Company Corpus

## 1. Tổng quan
Dự án này nhằm xây dựng một quy trình **GraphRAG (Graph Retrieval-Augmented Generation)** hoàn chỉnh. Khác với Flat RAG truyền thống vốn chỉ dựa trên độ tương đồng vector, GraphRAG tận dụng đồ thị tri thức để nắm bắt các mối quan hệ phức tạp giữa các thực thể, cho phép suy luận đa bước (multi-hop) chính xác hơn.

## 2. Quy định về Input (Đầu vào)

### 2.1. Nguồn dữ liệu
- **Tên bộ dữ liệu**: Tech Company Corpus.
- **Loại dữ liệu**: Văn bản thô không cấu trúc (bài báo, hồ sơ công ty, tin tức).

### 2.2. Định dạng Input
- **Input thô**: Các chuỗi văn bản hoặc tài liệu văn bản.
  - *Ví dụ*: `"OpenAI được thành lập bởi Sam Altman và Elon Musk vào năm 2015."`
- **Tiền xử lý**: Làm sạch cơ bản (loại bỏ ký tự đặc biệt, chuẩn hóa khoảng trắng) nếu cần thiết.

---

## 3. Quy trình xử lý RAG (GraphRAG Pipeline)

### 3.1. Giai đoạn 1: Lập chỉ mục & Trích xuất thực thể (Indexing)
Mục tiêu là chuyển đổi văn bản thô thành định dạng tri thức có cấu trúc (Triples - Bộ ba).
- **Cơ chế**: Sử dụng Mô hình ngôn ngữ lớn (LLM) với câu lệnh (prompt) cụ thể để trích xuất các thực thể và mối quan hệ của chúng.
- **Định dạng đầu ra (Triples)**: `(Chủ thể, Quan hệ, Đối tượng)`
  - *Ví dụ đầu ra*:
    - `(OpenAI, FOUNDED_BY, Sam Altman)`
    - `(OpenAI, FOUNDED_BY, Elon Musk)`
    - `(OpenAI, FOUNDED_IN, 2015)`

### 3.2. Giai đoạn 2: Xây dựng đồ thị (Construction)
Đẩy các bộ ba đã trích xuất vào thư viện **NetworkX**.
- **Công cụ**: 
  - **NetworkX**: Thư viện Python mạnh mẽ để xây dựng, thao tác và nghiên cứu cấu trúc của các mạng lưới phức tạp. Phù hợp cho việc xử lý linh hoạt các quan hệ và thực thể trong bộ nhớ.
- **Nhiệm vụ then chốt: Khử trùng lặp (Deduplication)**: Đảm bảo các thực thể giống nhau (ví dụ: "OpenAI" và "Open AI") được gộp thành một node duy nhất để duy trì tính toàn vẹn của đồ thị.

### 3.3. Giai đoạn 3: Logic truy vấn (Querying)
Khi người dùng đặt câu hỏi, hệ thống sẽ thực hiện các bước sau:
1.  **Trích xuất thực thể từ câu hỏi**: Xác định thực thể chính mà người dùng đang hỏi (ví dụ: câu hỏi "Ai là người sáng lập Google?" -> Thực thể: "Google").
2.  **Duyệt đồ thị (2-hop Search)**: 
    - Tìm node đại diện cho thực thể đã trích xuất.
    - Duyệt đồ thị để lấy tất cả các node liên quan trong phạm vi **2 bước (2-hop)** (hàng xóm của hàng xóm).
3.  **Văn bản hóa (Textualization)**: Chuyển đổi các đường đi và mối quan hệ tìm được từ đồ thị trở lại thành một đoạn văn bản tự nhiên để làm ngữ cảnh.
4.  **Phản hồi từ LLM**: Gửi "Ngữ cảnh đã văn bản hóa" + "Câu hỏi của người dùng" cho LLM để tạo ra câu trả lời cuối cùng.

---

## 4. Đánh giá & So sánh

### 4.1. Flat RAG (Hệ thống cơ sở)
- Sử dụng **Cơ sở dữ liệu Vector** (ChromaDB hoặc FAISS).
- Truy xuất ngữ cảnh dựa trên độ tương đồng cosine của các embedding.

### 4.2. Chỉ số đánh giá (Ragas Metrics)
Hệ thống sẽ được đánh giá dựa trên bộ chỉ số **Ragas (Retrieval Augmented Generation Assessment)** để đảm bảo tính khách quan:

- **Faithfulness (Tính trung thực)**: Đo lường mức độ chính xác của câu trả lời so với ngữ cảnh được truy xuất từ đồ thị (tránh lỗi ảo giác).
- **Answer Relevance (Độ liên quan của câu trả lời)**: Đánh giá mức độ phản hồi sát với trọng tâm câu hỏi của người dùng.
- **Context Precision (Độ chính xác của ngữ cảnh)**: Đo lường xem các node và quan hệ truy xuất được có thực sự liên quan đến câu hỏi hay không.
- **Context Recall (Khả năng gợi nhớ ngữ cảnh)**: Đánh giá xem hệ thống có truy xuất đủ thông tin cần thiết từ đồ thị để trả lời câu hỏi hay không (đặc biệt quan trọng với multi-hop).
- **Answer Correctness (Độ chính xác của câu trả lời)**: So sánh câu trả lời của hệ thống với đáp án mẫu (Ground Truth).

### 4.3. Benchmark So sánh
- **Accuracy (Multi-hop)**: Khả năng trả lời các câu hỏi phức tạp yêu cầu kết nối nhiều thông tin.
- **Hallucination Rate**: Xác định các trường hợp Flat RAG bị "ảo giác" trong khi GraphRAG cung cấp bằng chứng thực tế từ đồ thị.
- **Efficiency**: Lượng token tiêu thụ và thời gian xử lý khi xây dựng đồ thị so với lập chỉ mục vector.

---

## 5. Quy định về Output (Đầu ra)

### 5.1. Định dạng đầu ra
- **Loại**: Phản hồi bằng ngôn ngữ tự nhiên.
- **Cấu trúc**:
  - **Câu trả lời**: Câu trả lời trực tiếp cho câu hỏi của người dùng.
  - **Nguồn/Ngữ cảnh (Tùy chọn)**: Tóm tắt các thực thể và quan hệ được sử dụng để đưa ra câu trả lời (ví dụ: "Dựa trên dữ liệu đồ thị về OpenAI và Sam Altman...").

### 5.2. Ví dụ đầu ra
> **Câu hỏi**: "Elon Musk có liên quan gì đến OpenAI?"
> **Trả lời**: "Elon Musk là một trong những người sáng lập của OpenAI vào năm 2015, cùng với Sam Altman."

---

## 6. Công nghệ sử dụng (Stack)
- **Ngôn ngữ**: Python
- **LLM**: Ollama Cloud.
- **Thư viện đồ thị**: `networkx`.
- **Đánh giá**: Ragas Framework.
- **Trực quan hóa**: `matplotlib` (tích hợp với NetworkX).
