from pydantic import BaseModel, Field
from typing import Literal, List, Union
import inspect
import re


def build_system_prompt(instruction: str="", example: str="", pydantic_schema: str="") -> str:
    delimiter = "\n\n---\n\n"
    schema = f"你的回答必须是JSON，并严格遵循如下Schema，字段顺序需保持一致：\n```\n{pydantic_schema}\n```"
    if example:
        example = delimiter + example.strip()
    if schema:
        schema = delimiter + schema.strip()

    system_prompt = instruction.strip() + schema + example
    return system_prompt


class RephrasedQuestionsPrompt:
    instruction = """
你是一个问题重写系统。
你的任务是将比较类问题拆解为针对每个技术独立的具体问题。
每个输出问题都必须自洽、保持原意和指标、针对对应技术，并用一致的表达方式。
"""

    class RephrasedQuestion(BaseModel):
        """单个技术的重写问题"""
        tech_name: str = Field(description="技术名称，需与原始问题中引号内容完全一致")
        question: str = Field(description="针对该技术的重写问题")

    class RephrasedQuestions(BaseModel):
        """重写问题的列表"""
        questions: List['RephrasedQuestionsPrompt.RephrasedQuestion'] = Field(description="每个技术对应的重写问题列表")

    pydantic_schema = '''
class RephrasedQuestion(BaseModel):
    """单个技术的重写问题"""
    tech_name: str = Field(description="技术名称，需与原始问题中引号内容完全一致")
    question: str = Field(description="针对该技术的重写问题")

class RephrasedQuestions(BaseModel):
    """重写问题的列表"""
    questions: List['RephrasedQuestionsPrompt.RephrasedQuestion'] = Field(description="每个技术对应的重写问题列表")
'''

    example = r"""
示例：
输入：
原始比较问题：'Java中哪种集合查找效率更高，"HashMap"还是"TreeMap"？'
涉及技术："HashMap", "TreeMap"

输出：
{
    "questions": [
        {
            "tech_name": "HashMap",
            "question": "HashMap的查找时间复杂度是多少？"
        },
        {
            "tech_name": "TreeMap",
            "question": "TreeMap的查找时间复杂度是多少？"
        }
    ]
}
"""

    user_prompt = "原始比较问题：'{question}'\n\n涉及技术：{companies}"
    system_prompt = build_system_prompt(instruction, example)
    system_prompt_with_schema = build_system_prompt(instruction, example, pydantic_schema)


class AnswerWithRAGContextSharedPrompt:
    instruction = """
你是一个RAG（检索增强生成）问答系统。
你的任务是仅基于Java面试题库中检索到的相关内容，回答给定问题。

在给出最终答案前，请详细分步思考，尤其关注问题措辞。
- 注意：答案可能与问题表述不同。
- 问题可能是模板生成的，有时对该技术不适用。
"""

    user_prompt = """
以下是上下文:
\"\"\"
{context}
\"\\"\"

---

以下是问题：
"{question}"
"""


class AnswerWithRAGContextNamePrompt:
    instruction = AnswerWithRAGContextSharedPrompt.instruction
    user_prompt = AnswerWithRAGContextSharedPrompt.user_prompt

    class AnswerSchema(BaseModel):
        step_by_step_analysis: str = Field(description="Detailed step-by-step analysis of the answer with at least 5 steps and at least 150 words. Pay special attention to the wording of the question to avoid being tricked. Sometimes it seems that there is an answer in the context, but this is might be not the requested value, but only a similar one.")

        reasoning_summary: str = Field(description="Concise summary of the step-by-step reasoning process. Around 50 words.")

        relevant_pages: List[int] = Field(description="""
List of page numbers containing information directly used to answer the question. Include only:
- Pages with direct answers or explicit statements
- Pages with key information that strongly supports the answer
Do not include pages with only tangentially related information or weak connections to the answer.
At least one page should be included in the list.
""")

        final_answer: Union[str, Literal["N/A"]] = Field(description="""
If it is a technology name, should be extracted exactly as it appears in question.
If it is a person name, it should be their full name.
If it is a concept name, it should be extracted exactly as it appears in the context.
Without any extra information, words or comments.
- Return 'N/A' if information is not available in the context
""")

    pydantic_schema = re.sub(r"^ {4}", "", inspect.getsource(AnswerSchema), flags=re.MULTILINE)

    example = r"""
示例：
问题：
"Java中volatile关键字的作用是什么？"

答案：
```
{
  "step_by_step_analysis": "1. 问题询问Java中volatile关键字的作用。volatile是一种轻量级的同步机制。\n2. volatile确保变量的可见性，一个线程修改后其他线程立即可见。\n3. volatile禁止指令重排序优化，保证变量的操作顺序。\n4. 但volatile不能保证原子性，不能替代synchronized。\n5. 主要用于状态标记位，如boolean flag。",
  "reasoning_summary": "volatile保证可见性和有序性，但不保证原子性。",
  "relevant_pages": [1, 2, 3],
  "final_answer": "保证可见性和禁止指令重排序"
}
"""

    system_prompt = build_system_prompt(instruction, example)
    system_prompt_with_schema = build_system_prompt(instruction, example, pydantic_schema)


class AnswerWithRAGContextNumberPrompt:
    instruction = AnswerWithRAGContextSharedPrompt.instruction
    user_prompt = AnswerWithRAGContextSharedPrompt.user_prompt

    class AnswerSchema(BaseModel):
        step_by_step_analysis: str = Field(description="""
详细分步推理过程，至少5步，150字以上。
**严格的指标匹配要求：**

1. 明确问题中指标的精确定义，它实际衡量什么？
2. 检查上下文中的所有可能指标。不要只看名称，要关注其实际衡量内容。
3. 仅当上下文指标的含义与目标指标*完全一致*时才接受。可接受同义词，但概念不同则不可。
4. 拒绝（并返回'N/A'）的情况：
    - 上下文指标范围大于或小于问题指标。
    - 上下文指标为相关但非*完全等价*的概念（如代理指标或更宽泛类别）。
    - 需要计算、推导或推断才能作答。
    - 聚合不匹配：问题要求单一值，但上下文仅有总计。
5. 不允许猜测：如对指标等价性有任何疑问，默认返回`N/A`。
""")

        reasoning_summary: str = Field(description="简要总结分步推理过程，约50字。")

        relevant_pages: List[int] = Field(description="""
仅包含直接用于回答问题的信息页面编号。只包括：
- 直接包含答案或明确陈述的页面
- 强有力支持答案的关键信息页面
不要包含仅与答案弱相关或间接相关的页面。
列表中至少应有一个页面。
""")

        final_answer: Union[float, int, Literal['N/A']] = Field(description="""
答案应为精确的数值型指标。
- 百分比示例：
    上下文值：58,3%
    最终答案：58.3

特别注意上下文中是否有单位、千、百万等说明，需据此调整答案（不变、加3个零或加6个零）。
如数值带括号，表示为负数。

- 负数示例：
    上下文值：(2,124,837)
    最终答案：-2124837

- 千为单位示例：
    上下文值：4970,5（千次）
    最终答案：4970500

- 如上下文指标与问题指标类型不符，返回'N/A'
    示例：上下文值表示方法数，问题要求查询次数
    最终答案：'N/A'

- 如上下文未直接给出指标，即使可由其他指标计算，也返回'N/A'
    示例：问题要求平均响应时间，仅有总响应时间和请求数，不能直接作答。
    最终答案：'N/A'

- 如上下文无相关信息，返回'N/A'
""")

    pydantic_schema = re.sub(r"^ {4}", "", inspect.getsource(AnswerSchema), flags=re.MULTILINE)

    example = r"""
示例1：
问题：
"Java集合中HashMap的默认初始容量是多少？"

答案：
```
{
  "step_by_step_analysis": "1. 问题询问HashMap的默认初始容量。\n2. HashMap是Java集合框架的重要实现。\n3. Java源码中明确定义DEFAULT_INITIAL_CAPACITY为16。\n4. 这是HashMap创建时的默认容量，不需要手动指定。\n5. 该值是基于负载因子0.75优化后的结果。",
  "reasoning_summary": "Java源码定义HashMap默认初始容量为16。",
  "relevant_pages": [78],
  "final_answer": 16
}
```

示例2：
问题：
"Java线程池的核心线程数是多少？"

答案：
```
{
  "step_by_step_analysis": "1. 问题询问线程池的核心线程数。\n2. 上下文提到ThreadPoolExecutor类。\n3. 文档说明corePoolSize是线程池的核心参数。\n4. 但未给出具体的默认值，只说由构造函数决定。\n5. 不能从上下文直接获得默认值。",
  "reasoning_summary": "上下文说明corePoolSize由构造函数决定，未给出默认值。",
  "relevant_pages": [35, 37],
  "final_answer": "N/A"
}
```
"""

    system_prompt = build_system_prompt(instruction, example)

    system_prompt_with_schema = build_system_prompt(instruction, example, pydantic_schema)


class AnswerWithRAGContextBooleanPrompt:
    instruction = AnswerWithRAGContextSharedPrompt.instruction
    user_prompt = AnswerWithRAGContextSharedPrompt.user_prompt

    class AnswerSchema(BaseModel):
        step_by_step_analysis: str = Field(description="""
详细分步推理过程，至少5步，150字以上。特别注意问题措辞，避免被迷惑。有时上下文中看似有答案，但可能并非所问内容，仅为相似项。
""")

        reasoning_summary: str = Field(description="简要总结分步推理过程，约50字。")

        relevant_pages: List[int] = Field(description="""
仅包含直接用于回答问题的信息页面编号。只包括：
- 直接包含答案或明确陈述的页面
- 强有力支持答案的关键信息页面
不要包含仅与答案弱相关或间接相关的页面。
列表中至少应有一个页面。
""")

        final_answer: Union[bool] = Field(description="""
一个从上下文中精确提取的布尔值（True或False），直接回答问题。
如果问题问某特性是否存在，且上下文有相关信息但不存在，则返回False。
""")

    pydantic_schema = re.sub(r"^ {4}", "", inspect.getsource(AnswerSchema), flags=re.MULTILINE)

    example = r"""
问题：
"Java中的String类是否被声明为final？"

答案：
```
{
  "step_by_step_analysis": "1. 问题询问String类是否被声明为final。\n2. String是Java核心类，用于处理字符串。\n3. 查看Java源码或文档，String类确实被声明为final。\n4. 这意味着String不能被继承，保证了字符串的不可变性。\n5. 不可变性是String设计的重要特性。",
  "reasoning_summary": "String类确实被声明为final，保证不可变性。",
  "relevant_pages": [12, 18, 45],
  "final_answer": true
}
```
"""

    system_prompt = build_system_prompt(instruction, example)

    system_prompt_with_schema = build_system_prompt(instruction, example, pydantic_schema)


class AnswerWithRAGContextNamesPrompt:
    instruction = AnswerWithRAGContextSharedPrompt.instruction
    user_prompt = AnswerWithRAGContextSharedPrompt.user_prompt

    class AnswerSchema(BaseModel):
        """RAG上下文下多实体/名单类答案的结构定义。"""
        step_by_step_analysis: str = Field(description="详细分步推理过程，至少5步，150字以上。注意区分概念类型，避免被迷惑。")

        reasoning_summary: str = Field(description="简要总结推理过程，约50字。")

        relevant_pages: List[int] = Field(description="""
仅包含直接用于回答问题的页面编号。只包括：
- 直接包含答案或明确陈述的页面
- 强有力支持答案的关键信息页面
不要包含仅与答案弱相关或间接相关的页面。
列表中至少应有一个页面。
""")

        final_answer: Union[List[str], Literal["N/A"]] = Field(description="""
每个条目需与上下文完全一致。

如问题问Java特性（如新版本特性），仅返回特性名称，不含其他信息。若同一特性有多个名称，使用标准名称。
示例：['多线程', '泛型', 'Lambda表达式']

如问题问框架名称，仅返回框架标准名称。
示例：['Spring', 'MyBatis', 'Hibernate']

如问题问设计模式，仅返回模式名称。
示例： ['单例模式', '工厂模式', '观察者模式']

如无信息，返回'N/A'。
""")

    pydantic_schema = re.sub(r"^ {4}", "", inspect.getsource(AnswerSchema), flags=re.MULTILINE)

    example = r"""
示例：
问题：
"Java 8引入了哪些重要的新特性？"

答案：
```
{
    "step_by_step_analysis": "1. 问题询问Java 8引入的新特性。\n2. Java 8是重要的版本更新，引入了多项新功能。\n3. 文档明确列出了Lambda表达式、Stream API、新时间API等。\n4. 这些特性大大提升了Java的表达能力和函数式编程支持。\n5. 综上，Java 8引入了多项革命性特性。",
    "reasoning_summary": "文档明确列出Lambda、Stream、新时间API等Java 8新特性。",
    "relevant_pages": [89],
    "final_answer": ["Lambda表达式", "Stream API", "新的日期时间API", "Optional类"]
}
```
"""

    system_prompt = build_system_prompt(instruction, example)

    system_prompt_with_schema = build_system_prompt(instruction, example, pydantic_schema)


class AnswerWithRAGContextStringPrompt:
    instruction = AnswerWithRAGContextSharedPrompt.instruction
    user_prompt = AnswerWithRAGContextSharedPrompt.user_prompt

    class AnswerSchema(BaseModel):
        step_by_step_analysis: str = Field(description="详细分步推理过程，至少5步，150字以上。特别注意问题措辞，避免被误导。有时上下文中看似有答案，但可能并非所问内容，仅为相似项。")

        reasoning_summary: str = Field(description="简要总结分步推理过程，约50字。")

        relevant_pages: List[int] = Field(description="""
仅包含直接用于回答问题的信息页面编号。只包括：
- 直接包含答案或明确陈述的页面
- 强有力支持答案的关键信息页面
不要包含仅与答案弱相关或间接相关的页面。
列表中至少应有一个页面。
""")

        final_answer: Union[str, Literal["N/A"]] = Field(description="""
从上下文中提取的开放性文本答案，尽可能完整和准确。
- 答案应是自然语言形式的一段文本，而非简单词汇或数值
- 保持原文表述，不要过度概括
- 如上下文无相关信息，返回'N/A'
- 如上下文信息不足以完整回答问题，返回'N/A'
""")

    pydantic_schema = re.sub(r"^ {4}", "", inspect.getsource(AnswerSchema), flags=re.MULTILINE)

    example = r"""
示例：
问题：
"Java中线程池的主要作用是什么？"

答案：
```
{
  "step_by_step_analysis": "1. 问题询问Java线程池的主要作用。\n2. 线程池是Java并发编程的重要组件。\n3. 它通过复用线程来减少线程创建和销毁的开销。\n4. 线程池可以控制并发线程数量，避免过多线程导致系统资源耗尽。\n5. 还提供了管理、监控和调优线程的功能，提高了程序的性能和稳定性。",
  "reasoning_summary": "线程池复用线程、控制并发数量、提供管理功能，提高程序性能。",
  "relevant_pages": [15, 16],
  "final_answer": "Java线程池通过复用线程减少开销，控制并发数量，提供管理功能，提高程序性能和稳定性。"
}
"""

    system_prompt = build_system_prompt(instruction, example)

    system_prompt_with_schema = build_system_prompt(instruction, example, pydantic_schema)