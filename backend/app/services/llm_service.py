import json
import logging
from openai import OpenAI
from backend.app.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self._client = None
        self._model = settings.LLM_MODEL

    @property
    def client(self):
        if self._client is None:
            self._client = OpenAI(
                api_key=settings.XUNFEI_API_KEY,
                base_url=settings.XUNFEI_BASE_URL,
            )
        return self._client

    def chat(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        response = self.client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content

    def chat_json(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> dict:
        content = self.chat(system_prompt, user_prompt, temperature)
        try:
            content = content.strip()
            if content.startswith("```"):
                content = content.split("\n", 1)[1].rsplit("```", 1)[0]
            return json.loads(content)
        except json.JSONDecodeError:
            logger.warning("LLM 返回非 JSON，尝试修复: %s", content[:200])
            return {"raw_response": content}

    def evaluate_answer(self, question: str, correct_answer: str, user_answer: str) -> dict:
        try:
            system_prompt = """你是一个Java面试答案评估专家。请评估用户的答案，返回严格的JSON格式：
{
  "semantic_score": <0-100的整数，语义理解评分>,
  "missing_concepts": [<用户答案中遗漏的关键概念列表>],
  "wrong_concepts": [<用户答案中的错误概念列表>],
  "suggestions": [<针对性的改进建议列表>],
  "brief_feedback": "<50字以内的简短反馈>"
}

评分标准：
- 90-100：完全正确，概念完整
- 80-89：基本正确，有少量遗漏
- 60-79：部分正确，有明显遗漏或小错误
- 40-59：理解偏差较大
- 0-39：答案错误或与问题无关

只返回JSON，不要其他内容。"""

            user_prompt = f"""题目：{question}

参考答案：{correct_answer}

用户答案：{user_answer}"""

            return self.chat_json(system_prompt, user_prompt)
        except Exception as e:
            logger.error("LLM 评估失败: %s", e)
            return {
                "semantic_score": 50,
                "missing_concepts": [],
                "wrong_concepts": [],
                "suggestions": ["LLM 服务暂不可用，无法提供详细评估"],
                "brief_feedback": "评估服务暂时不可用",
            }

    def rephrase_question(self, question: str, correct_answer: str, question_type: str) -> str:
        try:
            system_prompt = f"""你是一个面试题重新表述专家。请用不同的方式重新表述下面的面试题，保持考察的核心知识点不变，但换一种问法。

题型：{question_type}
重新表述策略：
- 概念题：换问法（"什么是X" → "解释X的核心原理"）
- 对比题：换角度（"A和B的区别" → "在特定场景下选A还是B"）
- 场景题：换场景（"如何处理X" → "遇到类似问题怎么解决"）
- 实现题：换切入点（"如何实现X" → "实现X时需要注意哪些关键点"）
- 优缺点题：换方向（"X有什么优缺点" → "X在什么场景下不适用"）

只返回重新表述后的题目文本，不要其他内容。"""

            user_prompt = f"""原始题目：{question}

参考答案（用于确保不偏离知识点）：{correct_answer}"""

            return self.chat(system_prompt, user_prompt).strip()
        except Exception as e:
            logger.error("LLM 重新表述失败: %s, 使用原题", e)
            return question

    def generate_question(self, category: str, question_type: str, context: str) -> dict:
        try:
            system_prompt = """你是一个Java面试出题专家。请根据给定的技术领域和知识点生成一道面试题，返回严格的JSON格式：
{
  "question_text": "<面试题文本>",
  "correct_answer": "<参考答案>",
  "question_type": "<题型>"
}

只返回JSON，不要其他内容。"""

            user_prompt = f"""技术领域：{category}
题型要求：{question_type}
参考知识：{context}"""

            return self.chat_json(system_prompt, user_prompt, temperature=0.7)
        except Exception as e:
            logger.error("LLM 出题失败: %s, 使用备用题", e)
            return {
                "question_text": f"请阐述{category}中{question_type}相关的核心知识",
                "correct_answer": f"{category}是Java开发中的重要技术领域，{question_type}类问题需要从概念理解、实际应用和常见误区三个角度作答。",
                "question_type": question_type,
            }


llm_service = LLMService()
