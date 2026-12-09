import os
from typing import Dict, List

from claimtrace import ClaimTraceTracker, track_ai, track_rag, track_tool


tracker = ClaimTraceTracker(
    agent_name="ResearchAIAssistant",
    agent_framework="PythonNative",
    chat_session_id="cs_research_ai_demo",
    chat_session_title="AI Research Assistant Demo",
)


@track_rag(retriever_name="LocalKnowledgeBase", tracker=tracker)
def retrieve_context(query: str) -> List[Dict[str, object]]:
    """Truy xuất ngữ cảnh tham khảo cho câu hỏi nghiên cứu."""
    return [
        {
            "text": "RandomForestClassifier kết hợp nhiều cây quyết định giúp giảm overfitting.",
            "source": "internal://notes/random-forest",
            "score": 0.95,
        },
        {
            "text": "Chia train/test có stratify trước khi StandardScaler giúp tránh data leakage.",
            "source": "internal://notes/preprocessing",
            "score": 0.92,
        },
    ]


@track_tool(tool_name="summarize_metrics", tool_type="ALGORITHM", tracker=tracker)
def summarize_metrics(accuracy: float, f1_score: float) -> Dict[str, object]:
    """Đánh giá nhanh chất lượng mô hình từ các chỉ số."""
    status = "GOOD" if f1_score >= 0.9 else "NEEDS_TUNING"
    return {
        "accuracy": round(accuracy, 4),
        "f1_score": round(f1_score, 4),
        "status": status,
    }


@track_ai(
    provider="Google",
    model="gemini-2.5-flash",
    input_scope="literature_review",
    output_scope="scientific_report",
    format_type="markdown",
    temperature=0.2,
    is_agentic_chain=True,
    tracker=tracker,
    sync=True,
)
def ask_research_ai(prompt: str) -> Dict[str, object]:
    """Hàm gọi AI có gắn @track_ai để tự động ghi nhận phả hệ lên ClaimTrace."""
    docs = retrieve_context(prompt)
    summary = summarize_metrics(accuracy=0.9649, f1_score=0.9645)

    answer = (
        f"Dựa trên {len(docs)} tài liệu tham khảo và kết quả đánh giá "
        f"(accuracy={summary['accuracy']}, f1_score={summary['f1_score']}, "
        f"status={summary['status']}), mô hình RandomForest đạt hiệu năng ổn định."
    )

    return {
        "text": answer,
        "usage": {
            "prompt_tokens": 140,
            "completion_tokens": 55,
            "total_tokens": 195,
        },
        "model": "gemini-2.5-flash",
    }


def main() -> None:
    print(f"Backend online: {tracker.ping()}")
    result = ask_research_ai("Đánh giá kết quả huấn luyện RandomForest trên measurements.csv")
    print("AI Response:", result["text"])


if __name__ == "__main__":
    main()
