#!/usr/bin/env python
"""
Java面试题RAG系统Web界面
"""
from flask import Flask, render_template, request, jsonify
from pathlib import Path
import os
import json
import sys

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.pipeline import Pipeline, max_nst_o3m_config
from src.prompts import AnswerWithRAGContextStringPrompt
from src.questions_processing import QuestionsProcessor

app = Flask(__name__)

# 全局变量存储pipeline实例
pipeline = None

def init_pipeline():
    """初始化Pipeline"""
    global pipeline
    if pipeline is None:
        try:
            # 使用测试数据集
            test_data_path = Path("data/test_markdown")
            if not test_data_path.exists():
                # 如果test_markdown不存在，使用test_set
                test_data_path = Path("data/test_set")

            pipeline = Pipeline(test_data_path, run_config=max_nst_o3m_config)
            print(f"✅ Pipeline初始化成功，使用数据路径: {test_data_path}")
        except Exception as e:
            print(f"❌ Pipeline初始化失败: {str(e)}")
            pipeline = None

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/api/documents')
def get_documents():
    """获取文档列表"""
    try:
        documents = []
        data_path = Path("data/test_markdown")
        if not data_path.exists():
            data_path = Path("data/test_set")

        # 查找markdown文件
        md_files = list(data_path.glob("*.md"))
        for f in md_files:
            documents.append({
                'name': f.name,
                'path': str(f),
                'size': f.stat().st_size
            })

        return jsonify({
            'success': True,
            'documents': documents
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/questions')
def get_questions():
    """获取问题列表"""
    try:
        questions_file = Path("data/test_set/questions.json")
        if questions_file.exists():
            with open(questions_file, 'r', encoding='utf-8') as f:
                questions = json.load(f)

            # 添加一些示例问题
            sample_questions = [
                "Java中ArrayList和LinkedList的区别是什么？",
                "HashMap的工作原理是什么？",
                "volatile关键字的作用是什么？",
                "Java 8有哪些新特性？",
                "ConcurrentHashMap的实现原理是什么？"
            ]

            return jsonify({
                'success': True,
                'questions': questions,
                'sample_questions': sample_questions
            })
        else:
            return jsonify({
                'success': True,
                'questions': [],
                'sample_questions': [
                    "Java中ArrayList和LinkedList的区别是什么？",
                    "HashMap的工作原理是什么？",
                    "volatile关键字的作用是什么？",
                    "Java 8有哪些新特性？",
                    "ConcurrentHashMap的实现原理是什么？"
                ]
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/answer', methods=['POST'])
def get_answer():
    """获取答案"""
    try:
        data = request.get_json()
        question = data.get('question', '')

        if not question:
            return jsonify({
                'success': False,
                'error': '问题不能为空'
            })

        # 确保pipeline已初始化
        if pipeline is None:
            init_pipeline()
            if pipeline is None:
                return jsonify({
                    'success': False,
                    'error': '系统未初始化成功'
                })

        # 检查是否需要先处理文档
        processed_dir = Path("data/test_markdown/debug_data/03_reports_markdown")
        if not processed_dir.exists() or len(list(processed_dir.glob("*.json"))) == 0:
            # 处理文档
            print("🔄 正在处理文档...")

            # 解析文档
            pipeline.parse_markdown_reports_sequential()

            # 分块
            pipeline.chunk_reports()

            # 创建向量数据库
            pipeline.create_vector_dbs()

            print("✅ 文档处理完成")

        # 使用处理器回答问题
        processor = QuestionsProcessor(
            vector_db_dir=pipeline.paths.vector_db_dir,
            documents_dir=pipeline.paths.documents_dir,
            questions_file_path=None,
            new_challenge_pipeline=False
        )

        # 获取答案
        answer = processor.get_answer_for_topic(
            topic_name="Java基础",
            question=question,
            schema=AnswerWithRAGContextStringPrompt.system_prompt
        )

        return jsonify({
            'success': True,
            'question': question,
            'answer': answer
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/process', methods=['POST'])
def process_documents():
    """处理文档"""
    try:
        data = request.get_json()
        action = data.get('action', '')

        if pipeline is None:
            init_pipeline()
            if pipeline is None:
                return jsonify({
                    'success': False,
                    'error': '系统未初始化成功'
                })

        if action == 'parse':
            pipeline.parse_markdown_reports_sequential()
            return jsonify({'success': True, 'message': '文档解析完成'})

        elif action == 'chunk':
            pipeline.chunk_reports()
            return jsonify({'success': True, 'message': '文档分块完成'})

        elif action == 'vectorize':
            pipeline.create_vector_dbs()
            return jsonify({'success': True, 'message': '向量数据库创建完成'})

        else:
            return jsonify({
                'success': False,
                'error': '不支持的操作'
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    print("🚀 启动Java面试题RAG系统Web界面...")
    print("📍 访问地址: http://127.0.0.1:5000")
    print("⚠️  请确保已安装所需依赖: pip install flask")

    # 初始化pipeline
    init_pipeline()

    # 启动Flask应用
    app.run(debug=True, host='0.0.0.0', port=5000)