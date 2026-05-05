# indexing.py
import re
import json
from utils import print_step

def extract_triples(model, model_name, chunks):
    print_step(f"PHASE 3 - INDEXING & EXTRACTION ({model_name})")
    all_triples = []
    
    system_prompt = """
    Bạn là một chuyên gia trích xuất tri thức. Nhiệm vụ của bạn là trích xuất các thực thể (entities) 
    và mối quan hệ (relations) từ đoạn văn bản dưới đây dưới dạng các bộ ba (Subject, Predicate, Object).
    
    Yêu cầu:
    1. Trả về kết quả dưới dạng danh sách JSON các list. Ví dụ: [["OpenAI", "FOUNDED_BY", "Sam Altman"], ...]
    2. Chỉ trả về JSON, không giải thích gì thêm.
    3. Ngôn ngữ của Subject và Object nên giữ nguyên như trong văn bản.
    4. Predicate nên viết bằng Tiếng Anh in hoa, dùng dấu gạch dưới (ví dụ: FOUNDED_BY, INVESTED_IN, DEVELOPED).
    """

    for i, chunk in enumerate(chunks):
        print(f"[*] Processing chunk {i+1}/{len(chunks)}...")
        try:
            # Gemini call
            response = model.generate_content(f"{system_prompt}\n\nVăn bản: {chunk[:8000]}")
            
            content = response.text
            # Tìm JSON trong response
            json_match = re.search(r"\[\s*\[.*\]\s*\]", content, re.DOTALL)
            if json_match:
                triples = json.loads(json_match.group())
                all_triples.extend(triples)
                print(f"    - Extracted {len(triples)} triples.")
            else:
                print(f"    - Error: No JSON triples found in Gemini response for chunk {i+1}")
        except Exception as e:
            print(f"    - Error processing chunk {i+1}: {e}")
            
    print(f"\n[Done] Total triples extracted: {len(all_triples)}")
    return all_triples
