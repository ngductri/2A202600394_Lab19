# benchmark.py
"""
20 câu hỏi benchmark để so sánh Flat RAG vs GraphRAG.
Bao gồm các câu hỏi đơn bước (single-hop) và đa bước (multi-hop)
để kiểm tra khả năng suy luận qua đồ thị.
"""

BENCHMARK_QUESTIONS = [
    # --- Single-hop (Dễ - cả 2 hệ thống nên trả lời đúng) ---
    {
        "id": 1,
        "type": "single-hop",
        "question": "OpenAI được thành lập vào năm nào?",
        "ground_truth": "OpenAI được thành lập vào tháng 12 năm 2015."
    },
    {
        "id": 2,
        "type": "single-hop",
        "question": "Ai là CEO hiện tại của Microsoft?",
        "ground_truth": "Satya Nadella là CEO của Microsoft từ năm 2014."
    },
    {
        "id": 3,
        "type": "single-hop",
        "question": "Nvidia được sáng lập bởi ai?",
        "ground_truth": "Nvidia được sáng lập bởi Jensen Huang, Chris Malachowsky và Curtis Priem năm 1993."
    },
    {
        "id": 4,
        "type": "single-hop",
        "question": "Anthropic phát triển mô hình AI nào?",
        "ground_truth": "Anthropic phát triển dòng mô hình Claude, bao gồm Claude 3 với các phiên bản Haiku, Sonnet và Opus."
    },
    {
        "id": 5,
        "type": "single-hop",
        "question": "Trụ sở chính của Mistral AI ở đâu?",
        "ground_truth": "Mistral AI có trụ sở tại Paris, Pháp."
    },

    # --- Multi-hop (Trung bình - GraphRAG nên vượt trội) ---
    {
        "id": 6,
        "type": "multi-hop",
        "question": "Ai đồng sáng lập cả OpenAI và xAI?",
        "ground_truth": "Elon Musk đồng sáng lập OpenAI năm 2015 và sau đó thành lập xAI vào năm 2023."
    },
    {
        "id": 7,
        "type": "multi-hop",
        "question": "Công ty nào đầu tư vào cả OpenAI và phát triển Copilot?",
        "ground_truth": "Microsoft đầu tư vào OpenAI (1 tỷ USD năm 2019, thêm 10 tỷ USD năm 2023) và phát triển thương hiệu Copilot."
    },
    {
        "id": 8,
        "type": "multi-hop",
        "question": "Mustafa Suleyman từng làm việc ở đâu trước khi gia nhập Microsoft?",
        "ground_truth": "Mustafa Suleyman đồng sáng lập DeepMind, sau đó được Microsoft thuê vào tháng 3/2024 cùng Karén Simonyan từ Inflection AI."
    },
    {
        "id": 9,
        "type": "multi-hop",
        "question": "Những nhà sáng lập Mistral AI từng làm việc tại những công ty AI nào?",
        "ground_truth": "Arthur Mensch từ DeepMind, Guillaume Lample và Timothée Lacroix từ Meta."
    },
    {
        "id": 10,
        "type": "multi-hop",
        "question": "Mối liên hệ giữa Anthropic và OpenAI là gì?",
        "ground_truth": "Anthropic được thành lập năm 2021 bởi Dario Amodei (cựu Phó chủ tịch nghiên cứu OpenAI) và Daniela Amodei, rời OpenAI do lo ngại về thương mại hóa."
    },

    # --- Complex multi-hop (Khó - Flat RAG rất dễ bị ảo giác) ---
    {
        "id": 11,
        "type": "complex-multi-hop",
        "question": "Elon Musk có liên quan gì đến cả OpenAI, Tesla AI và xAI?",
        "ground_truth": "Elon Musk đồng sáng lập OpenAI (2015), điều hành Tesla với hệ thống FSD và Dojo, và thành lập xAI (2023) để cạnh tranh với OpenAI."
    },
    {
        "id": 12,
        "type": "complex-multi-hop",
        "question": "Những công ty nào đã đầu tư vào Anthropic và mỗi công ty đầu tư bao nhiêu?",
        "ground_truth": "Amazon cam kết đầu tư 4 tỷ USD, Google đầu tư 2 tỷ USD vào Anthropic."
    },
    {
        "id": 13,
        "type": "complex-multi-hop",
        "question": "Microsoft sử dụng chip GPU của hãng nào và tự phát triển chip AI tên gì?",
        "ground_truth": "Microsoft sử dụng GPU Nvidia H100 trên Azure và tự phát triển chip AI Maia 100."
    },
    {
        "id": 14,
        "type": "complex-multi-hop",
        "question": "So sánh chiến lược mã nguồn mở của Meta AI và Mistral AI.",
        "ground_truth": "Meta phát hành Llama dưới dạng open-weights. Mistral AI phát triển cả mô hình mở (Mixtral) và mô hình đóng (Mistral Large), hợp tác chiến lược với Microsoft Azure."
    },
    {
        "id": 15,
        "type": "complex-multi-hop",
        "question": "Aidan Gomez nổi tiếng với công trình nghiên cứu nào và ông sáng lập công ty gì?",
        "ground_truth": "Aidan Gomez là đồng tác giả bài báo 'Attention Is All You Need' khai sinh kiến trúc Transformer, và sáng lập Cohere."
    },
    {
        "id": 16,
        "type": "complex-multi-hop",
        "question": "Những khách hàng lớn nào của Nvidia cũng là đối thủ cạnh tranh trong lĩnh vực AI?",
        "ground_truth": "Microsoft, Google, Meta và Tesla đều là khách hàng mua GPU Nvidia nhưng cũng cạnh tranh trong lĩnh vực AI với nhau."
    },
    {
        "id": 17,
        "type": "complex-multi-hop",
        "question": "xAI sử dụng phần cứng gì và lợi thế dữ liệu của Grok là gì?",
        "ground_truth": "xAI xây dựng siêu máy tính Colossus sử dụng hơn 100.000 chip Nvidia H100. Grok có lợi thế tiếp cận dữ liệu thời gian thực từ mạng xã hội X (Twitter)."
    },
    {
        "id": 18,
        "type": "complex-multi-hop",
        "question": "DeepMind và Google Brain có mối liên hệ gì và ai lãnh đạo đơn vị hợp nhất?",
        "ground_truth": "CEO Sundar Pichai hợp nhất DeepMind và Google Brain thành Google DeepMind vào tháng 4/2023, do Demis Hassabis lãnh đạo."
    },
    {
        "id": 19,
        "type": "complex-multi-hop",
        "question": "Tesla sử dụng phương pháp gì khác biệt so với Waymo trong xe tự lái?",
        "ground_truth": "Tesla dùng 'Vision Only' chỉ sử dụng camera và mạng thần kinh, trong khi Waymo sử dụng Lidar và bản đồ độ phân giải cao."
    },
    {
        "id": 20,
        "type": "complex-multi-hop",
        "question": "Phương pháp Constitutional AI của Anthropic khác gì so với RLHF truyền thống?",
        "ground_truth": "Constitutional AI dạy mô hình tuân theo bộ nguyên tắc đạo đức viết sẵn (hiến pháp), thay vì chỉ dựa vào phản hồi con người (RLHF) vốn có thể chủ quan và không nhất quán."
    },
]
