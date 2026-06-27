import re
from backend.app.services.llm_service import llm_service


class EvaluationService:
    WEIGHTS = {
        "semantic": 0.4,
        "similarity": 0.35,
        "keyword": 0.25,
    }

    def evaluate(self, question: str, correct_answer: str, user_answer: str) -> dict:
        semantic_result = llm_service.evaluate_answer(question, correct_answer, user_answer)
        semantic_score = float(semantic_result.get("semantic_score", 50))

        similarity_score = self._calc_similarity(user_answer, correct_answer)
        keyword_score = self._calc_keyword_overlap(user_answer, correct_answer)

        final_score = (
            self.WEIGHTS["semantic"] * semantic_score
            + self.WEIGHTS["similarity"] * similarity_score
            + self.WEIGHTS["keyword"] * keyword_score
        )
        final_score = round(min(100, max(0, final_score)), 1)

        return {
            "score": final_score,
            "similarity_score": round(similarity_score, 1),
            "keyword_score": round(keyword_score, 1),
            "semantic_score": round(semantic_score, 1),
            "missing_concepts": semantic_result.get("missing_concepts", []),
            "wrong_concepts": semantic_result.get("wrong_concepts", []),
            "suggestions": semantic_result.get("suggestions", []),
            "brief_feedback": semantic_result.get("brief_feedback", ""),
            "is_correct": final_score >= 80,
        }

    def _calc_similarity(self, text1: str, text2: str) -> float:
        try:
            from backend.app.services.rag_service import rag_service
            rag_service.initialize()
            from retrieval import VectorRetriever
            similarity = VectorRetriever.get_strings_cosine_similarity(text1, text2)
            return similarity * 100
        except Exception:
            return 50.0

    def _calc_keyword_overlap(self, user_answer: str, correct_answer: str) -> float:
        def extract_keywords(text: str) -> set[str]:
            stop_words = {"的", "了", "是", "在", "和", "与", "及", "或", "不", "也", "都", "还", "就", "要", "会", "能", "可以", "有", "为", "对", "从", "中", "到", "被", "把", "让", "向", "以", "上", "下"}
            words = re.findall(r'[一-鿿]{2,}|[a-zA-Z][a-zA-Z0-9]*', text)
            return {w for w in words if w not in stop_words and len(w) >= 2}

        user_kw = extract_keywords(user_answer)
        correct_kw = extract_keywords(correct_answer)

        if not correct_kw:
            return 100.0 if not user_kw else 0.0

        overlap = len(user_kw & correct_kw)
        return (overlap / len(correct_kw)) * 100


evaluation_service = EvaluationService()
