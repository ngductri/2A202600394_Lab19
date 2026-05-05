# Kế hoạch Triển khai: Hệ thống GraphRAG (Tech Company Corpus)

Tài liệu này chi tiết hóa lộ trình xây dựng và các phương pháp triển khai hệ thống GraphRAG sử dụng Ollama Cloud và NetworkX.

---

## 1. Các Giai đoạn Triển khai (Implementation Phases)

### Giai đoạn 1: Thiết lập & Chuẩn bị (Environment Setup)
- **Mục tiêu**: Chuẩn bị môi trường Python và kết nối LLM.
- **Công việc**:
  - Cài đặt thư viện: `pip install networkx matplotlib ollama ragas pandas`.
  - Cấu hình biến môi trường cho Ollama Cloud (URL, Model Name).
  - Chuẩn bị dữ liệu mẫu (Tech Company Corpus).

### Giai đoạn 2: Chuẩn bị dữ liệu (Data Preparation)
- **Mục tiêu**: Thu thập và làm sạch bộ dữ liệu Tech Company Corpus.
- **Công việc**:
  - Thu thập dữ liệu từ các nguồn (file văn bản, crawl từ web hoặc bộ dataset có sẵn).
  - Làm sạch văn bản: Loại bỏ các ký tự rác, chuẩn hóa bảng mã, loại bỏ HTML tags (nếu có).
  - **Chunking**: Chia nhỏ tài liệu thành các đoạn văn (chunks) có kích thước phù hợp (ví dụ: 500-1000 tokens) để đảm bảo LLM trích xuất tri thức chính xác mà không bị mất ngữ cảnh.

### Giai đoạn 3: Trích xuất tri thức (Indexing & Extraction)
- **Mục tiêu**: Chuyển đổi văn bản thô thành bộ ba (Triples).
- **Phương pháp**: 
  - Thiết kế System Prompt tối ưu để LLM trích xuất thực thể (Node) và quan hệ (Edge) dưới dạng JSON hoặc Tuple.
  - Sử dụng Ollama Cloud để xử lý song song các chunks dữ liệu nhằm tăng tốc độ Indexing.
- **Đầu ra**: Danh sách các bộ ba `(subject, predicate, object)`.

### Giai đoạn 4: Xây dựng đồ thị (Graph Construction)
- **Mục tiêu**: Ánh xạ dữ liệu vào NetworkX.
- **Công việc**:
  - Khởi tạo `nx.MultiDiGraph()`.
  - Viết hàm xử lý **Deduplication**: Chuẩn hóa tên thực thể (ví dụ: "Google Inc" -> "Google") trước khi tạo node.
  - Thêm cạnh (edges) kèm thuộc tính (ví dụ: loại quan hệ, trọng số).
  - Trực quan hóa sơ bộ bằng Matplotlib.

### Giai đoạn 5: Công cụ Truy vấn (Retrieval & Generation)
- **Mục tiêu**: Thực hiện quy trình GraphRAG hoàn chỉnh.
- **Quy trình code**:
  - `extract_query_entities(query)`: Dùng LLM tìm thực thể trọng tâm.
  - `get_2_hop_context(entity)`: Sử dụng NetworkX để tìm láng giềng cấp 1 và cấp 2.
  - `textualize_subgraph(subgraph)`: Chuyển đổi các cạnh và node tìm được thành văn bản tự nhiên.
  - `generate_final_answer(context, query)`: LLM tổng hợp câu trả lời.

### Giai đoạn 6: Đánh giá & Tối ưu (Evaluation)
- **Mục tiêu**: Đo lường chất lượng bằng Ragas.
- **Công việc**:
  - Xây dựng tập dữ liệu kiểm thử (Question, Context, Ground Truth).
  - Chạy script đánh giá Ragas cho cả Flat RAG và GraphRAG.
  - So sánh kết quả dựa trên các chỉ số Faithfulness và Context Recall.

---

## 2. Phương pháp & Kỹ thuật (Methodology)

### 2.1. Phương pháp Trích xuất (Knowledge Extraction)
Sử dụng kỹ thuật **Few-shot Prompting** để hướng dẫn LLM trích xuất đúng định dạng. Đảm bảo phân biệt rõ giữa "Thực thể" (Ví dụ: "Apple") và "Thuộc tính" (Ví dụ: "Năm thành lập: 1976").

### 2.2. Phương pháp Duyệt Đồ thị (Graph Traversal)
Sử dụng thuật toán **Breadth-First Search (BFS)** giới hạn độ sâu (depth=2). Đây là kỹ thuật cốt lõi giúp lấy được ngữ cảnh liên quan mà không làm loãng thông tin bởi quá nhiều node không cần thiết.

### 2.3. Phương pháp Đánh giá (Assessment)
Sử dụng mô hình **LLM-as-a-Judge** thông qua Ragas. Đây là phương pháp tiên tiến nhất hiện nay để đánh giá hệ thống RAG khi không có đáp án cứng (Hard Labels).

---

## 3. Các Use Case cụ thể (Use Cases)

### Use Case 1: Truy vấn Quan hệ Gián tiếp (Indirect Relationships)
- **Câu hỏi**: "Nhà đầu tư của công ty mà Sam Altman sáng lập là ai?"
- **Cách xử lý**: GraphRAG sẽ nhảy từ `Sam Altman` -> `OpenAI` -> `Microsoft/Khosla Ventures`.
- **Giá trị**: Flat RAG thường thất bại nếu thông tin về nhà đầu tư nằm ở một đoạn văn khác với thông tin về người sáng lập.

### Use Case 2: Phân tích Hệ sinh thái (Ecosystem Analysis)
- **Câu hỏi**: "Những công ty nào có mối liên hệ mật thiết với hệ sinh thái AI của Microsoft?"
- **Cách xử lý**: Truy xuất tất cả các node lân cận của node `Microsoft` có quan hệ liên quan đến `AI` hoặc `Partnership`.

### Use Case 3: Phát hiện Mâu thuẫn Thông tin
- **Câu hỏi**: "Năm thành lập của OpenAI là khi nào?" (Trong trường hợp có nhiều nguồn tin khác nhau).
- **Cách xử lý**: Đồ thị sẽ hiển thị các cạnh mâu thuẫn từ nhiều nguồn, giúp hệ thống đưa ra phản hồi đa chiều.

---

## 4. Kế hoạch Dự phòng (Contingency Plan)
- Nếu Ollama Cloud bị chậm: Triển khai hàng đợi (queue) hoặc xử lý batch cho giai đoạn Indexing.
- Nếu đồ thị quá lớn: Áp dụng kỹ thuật **Graph Clustering** hoặc **Community Detection** để thu hẹp vùng tìm kiếm ngữ cảnh.
