# evaluation.py
import os
import pandas as pd
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from utils import print_step

def run_evaluation(model, model_name, questions, answers, contexts, ground_truths):
    print_step("PHASE 6 - EVALUATION (RAGAS WITH GEMINI)")
    
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("[!] GEMINI_API_KEY not found. Skipping evaluation.")
        return None

    print(f"[*] Initializing Gemini Evaluator: {model_name}")
    
    try:
        # Sử dụng LangChain Google GenAI cho Ragas
        langchain_llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0
        )
        
        langchain_embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

        print(f"[*] Preparing dataset for Ragas...")
        data = {
            "question": questions,
            "answer": answers,
            "contexts": [[c] for c in contexts],
            "ground_truth": ground_truths
        }
        
        dataset = Dataset.from_dict(data)
        
        print("[*] Running Ragas evaluation with Gemini...")
        
        result = evaluate(
            dataset,
            metrics=[
                faithfulness,
                answer_relevancy,
                context_precision,
                context_recall,
            ],
            llm=langchain_llm,
            embeddings=langchain_embeddings
        )
        
        # Hiển thị kết quả
        print("\n" + "="*30)
        print("RAGAS EVALUATION RESULTS (GEMINI)")
        print("="*30)
        
        df = result.to_pandas()
        cols_to_show = ['question'] + [m.name for m in [faithfulness, answer_relevancy, context_precision, context_recall] if m.name in df.columns]
        print(df[cols_to_show])
        
        print("\nSummary Scores:")
        for metric, score in result.items():
            print(f"- {metric}: {score:.4f}")
            
        return df

    except Exception as e:
        print(f"\n[!] Error during Ragas evaluation: {e}")
        return None
