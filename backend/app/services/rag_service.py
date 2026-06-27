import sys
import os
import json
from pathlib import Path
from typing import Optional

from backend.app.config import settings


class RAGService:
    """封装现有 src/ 模块的 RAG 检索能力"""

    def __init__(self):
        self._initialized = False
        self.vector_db_dir: Optional[Path] = None
        self.documents_dir: Optional[Path] = None

    def initialize(self, data_path: Optional[str] = None):
        if self._initialized:
            return

        project_root = Path(__file__).resolve().parents[3]
        src_dir = project_root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))

        if data_path is None:
            data_path = project_root / "data" / "test_markdown"
            if not data_path.exists():
                data_path = project_root / "data" / "test_set"

        self.data_path = Path(data_path)

        os.environ.setdefault("DASHSCOPE_API_KEY", settings.DASHSCOPE_API_KEY)
        os.environ.setdefault("OPENAI_API_KEY", settings.OPENAI_API_KEY)

        self._initialized = True

    def retrieve_context(self, question: str, category: str, top_n: int = 5) -> list[dict]:
        self.initialize()

        from retrieval import VectorRetriever

        if self.vector_db_dir is None or self.documents_dir is None:
            databases_path = self.data_path / "databases"
            self.vector_db_dir = databases_path / "vector_dbs"
            self.documents_dir = databases_path / "chunked_reports"

        if not self.vector_db_dir.exists():
            self._run_pipeline()

        retriever = VectorRetriever(
            vector_db_dir=self.vector_db_dir,
            documents_dir=self.documents_dir,
            embedding_provider="dashscope",
        )

        results = retriever.retrieve_by_company_name(
            company_name=category,
            query=question,
            top_n=top_n,
            return_parent_pages=True,
        )
        return results

    def get_knowledge_base_topics(self) -> list[str]:
        self.initialize()

        documents_dir = self.documents_dir or self.data_path / "databases" / "chunked_reports"
        if not documents_dir.exists():
            return []

        topics = []
        for f in documents_dir.glob("*.json"):
            with open(f, "r", encoding="utf-8") as fh:
                doc = json.load(fh)
                company_name = doc.get("metainfo", {}).get("company_name", "")
                if company_name:
                    topics.append(company_name)
        return topics

    def _run_pipeline(self):
        from pipeline import Pipeline, max_nst_o3m_config

        pipeline = Pipeline(self.data_path, run_config=max_nst_o3m_config)
        pipeline.parse_markdown_reports_sequential()
        pipeline.merge_reports()
        pipeline.export_reports_to_markdown()
        pipeline.chunk_reports()
        pipeline.create_vector_dbs()

        databases_path = self.data_path / "databases"
        self.vector_db_dir = databases_path / "vector_dbs"
        self.documents_dir = databases_path / "chunked_reports"


rag_service = RAGService()
