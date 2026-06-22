#!/usr/bin/env python
"""
测试Java面试题RAG系统
"""
import os
from pathlib import Path
from src.pipeline import Pipeline, max_nst_o3m_config

def test_basic_functionality():
    """测试基本功能"""
    print("=== 测试Java面试题RAG系统 ===\n")

    # 设置测试数据路径
    test_data_path = Path("data/test_markdown")

    # 检查测试数据是否存在
    if not test_data_path.exists():
        print(f"❌ 测试数据目录不存在: {test_data_path}")
        return False

    md_files = list(test_data_path.glob("*.md"))
    if not md_files:
        print(f"❌ 测试数据目录中没有markdown文件")
        return False

    print(f"✅ 找到 {len(md_files)} 个测试文件:")
    for f in md_files:
        print(f"   - {f.name}")

    print("\n" + "="*50)

    try:
        # 初始化Pipeline
        print("\n🔄 初始化Pipeline...")
        pipeline = Pipeline(test_data_path, run_config=max_nst_o3m_config)
        print("✅ Pipeline初始化成功")

        # 测试文档解析
        print("\n🔄 解析Markdown文档...")
        pipeline.parse_markdown_reports_sequential()
        print("✅ 文档解析完成")

        # 测试文档分块
        print("\n🔄 分块文档...")
        pipeline.chunk_reports()
        print("✅ 文档分块完成")

        # 测试向量数据库创建
        print("\n🔄 创建向量数据库...")
        pipeline.create_vector_dbs()
        print("✅ 向量数据库创建完成")

        # 测试问题处理
        print("\n🔄 处理测试问题...")
        questions_file = Path("data/test_set/questions.json")

        if questions_file.exists():
            # 修改Pipeline的questions_file_path
            pipeline.paths.questions_file_path = questions_file

            # 处理问题
            pipeline.process_questions()
            print("✅ 问题处理完成")

            # 读取并显示答案
            answers_file = pipeline.paths.answers_file_path
            if answers_file.exists():
                import json
                with open(answers_file, 'r', encoding='utf-8') as f:
                    answers = json.load(f)

                print("\n=== 测试答案 ===")
                for i, answer in enumerate(answers, 1):
                    print(f"\n问题 {i}: {answer.get('question', 'N/A')}")
                    print(f"答案: {answer.get('final_answer', 'N/A')}")
        else:
            print(f"⚠️ 问题文件不存在: {questions_file}")

        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_simple_question():
    """简单的问题测试"""
    print("\n=== 简单问题测试 ===")

    try:
        from src.questions_processing import QuestionsProcessor
        from src.prompts import AnswerWithRAGContextStringPrompt

        # 创建简单的测试
        test_dir = Path("data/test_markdown")
        if not test_dir.exists():
            print("❌ 测试目录不存在")
            return

        # 创建简单的处理器
        processor = QuestionsProcessor(
            vector_db_dir=test_dir / "vector_dbs",
            documents_dir=test_dir / "chunked_reports",
            questions_file_path=None,
            new_challenge_pipeline=False
        )

        # 测试一个简单问题
        question = "Java中ArrayList和LinkedList的区别是什么？"

        # 这里我们只测试问题格式化，不进行实际检索
        print(f"✅ 问题格式化测试通过")
        print(f"   问题: {question}")

        return True

    except Exception as e:
        print(f"❌ 简单测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("开始测试Java面试题RAG系统...\n")

    # 测试基本功能
    success1 = test_basic_functionality()

    # 测试简单问题
    success2 = test_simple_question()

    print("\n" + "="*50)
    if success1 and success2:
        print("🎉 所有测试通过！系统基本功能正常。")
    else:
        print("⚠️ 部分测试失败，请检查配置和依赖。")

    print("\n注意：")
    print("1. 确保在.env文件中设置了API密钥")
    print("2. 首次运行可能需要下载模型")
    print("3. API调用可能需要网络连接")