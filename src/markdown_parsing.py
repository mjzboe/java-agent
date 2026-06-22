import os
import json
from pathlib import Path
from typing import List, Dict, Any
import logging
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time

@dataclass
class ParsedDocument:
    """解析后的文档结构"""
    metainfo: Dict[str, Any]
    content: Dict[str, Any]

class MarkdownParser:
    """Markdown文档解析器"""

    def __init__(self, output_dir: Path, csv_metadata_path: Path = None):
        self.output_dir = Path(output_dir)
        self.csv_metadata_path = Path(csv_metadata_path) if csv_metadata_path else None
        self.debug_data_path = None
        self.logger = logging.getLogger(__name__)

    def parse_markdown_file(self, file_path: Path) -> ParsedDocument:
        """解析单个Markdown文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 提取元信息（从文件名）
            metainfo = {
                "file_name": file_path.name,
                "company_name": file_path.stem,  # 使用文件名作为公司名
                "sha1_name": file_path.stem,  # 使用文件名作为sha1
                "file_path": str(file_path),
                "parse_time": time.strftime("%Y-%m-%d %H:%M:%S")
            }

            # 简单的Markdown解析 - 按行分割并识别标题
            lines = content.split('\n')
            pages = []
            chunks = []
            current_page = {
                "page": 1,
                "text": "",
                "chunks": []
            }
            chunk_counter = 0

            for line_num, line in enumerate(lines, 1):
                line = line.strip()

                # 遇到标题时，创建新的页面
                if line.startswith('#'):
                    # 保存上一个页面的chunks
                    if current_page["text"].strip():
                        for chunk in chunks:
                            current_page["chunks"].append(chunk)
                        pages.append(current_page)

                    # 开始新页面
                    current_page = {
                        "page": len(pages) + 1,
                        "text": line + '\n',
                        "chunks": []
                    }
                    chunks = []
                    chunk_counter = 0
                else:
                    # 添加到当前页面
                    if line:
                        current_page["text"] += line + '\n'

                    # 按一定长度分块
                    if current_page["text"] and len(current_page["text"]) > 500:
                        chunk = {
                            "chunk_id": chunk_counter,
                            "page": current_page["page"],
                            "text": current_page["text"][-500:].strip(),
                            "line_start": max(0, line_num - 10),
                            "line_end": line_num
                        }
                        chunks.append(chunk)
                        chunk_counter += 1
                        # 清空当前文本，避免重复
                        current_page["text"] = ""

            # 添加最后一个页面
            if current_page["text"].strip():
                for chunk in chunks:
                    current_page["chunks"].append(chunk)
                pages.append(current_page)

            # 构建文档内容
            doc_content = {
                "pages": pages,
                "chunks": []
            }

            # 收集所有chunks
            for page in pages:
                doc_content["chunks"].extend(page["chunks"])

            return ParsedDocument(
                metainfo=metainfo,
                content=doc_content
            )

        except Exception as e:
            self.logger.error(f"Error parsing {file_path}: {str(e)}")
            raise

    def parse_and_export(self, doc_dir: Path):
        """顺序解析文档目录"""
        self.output_dir.mkdir(parents=True, exist_ok=True)

        md_files = list(doc_dir.glob("*.md"))
        if not md_files:
            self.logger.warning(f"No markdown files found in {doc_dir}")
            return

        self.logger.info(f"Found {len(md_files)} markdown files to parse")

        for md_file in md_files:
            try:
                parsed_doc = self.parse_markdown_file(md_file)

                # 保存解析结果
                output_file = self.output_dir / f"{md_file.stem}.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "metainfo": parsed_doc.metainfo,
                        "content": parsed_doc.content
                    }, f, ensure_ascii=False, indent=2)

                self.logger.info(f"Successfully parsed and saved: {output_file}")

            except Exception as e:
                self.logger.error(f"Failed to parse {md_file}: {str(e)}")
                continue

    def parse_and_export_parallel(self, input_doc_paths: List[Path], optimal_workers: int = 4, chunk_size: int = 1):
        """并行解析文档"""
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 分配任务
        tasks = []
        for i in range(0, len(input_doc_paths), chunk_size):
            chunk = input_doc_paths[i:i + chunk_size]
            tasks.append(chunk)

        self.logger.info(f"Starting parallel parsing with {optimal_workers} workers, {len(tasks)} tasks")

        with ThreadPoolExecutor(max_workers=optimal_workers) as executor:
            future_to_task = {
                executor.submit(self._parse_chunk, chunk): chunk
                for chunk in tasks
            }

            for future in as_completed(future_to_task):
                chunk = future_to_task[future]
                try:
                    future.result()
                    self.logger.info(f"Completed parsing chunk with {len(chunk)} files")
                except Exception as e:
                    self.logger.error(f"Error in chunk parsing: {str(e)}")

    def _parse_chunk(self, doc_paths: List[Path]):
        """解析一个文档块"""
        for doc_path in doc_paths:
            try:
                parsed_doc = self.parse_markdown_file(doc_path)

                # 保存解析结果
                output_file = self.output_dir / f"{doc_path.stem}.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "metainfo": parsed_doc.metainfo,
                        "content": parsed_doc.content
                    }, f, ensure_ascii=False, indent=2)

            except Exception as e:
                self.logger.error(f"Failed to parse {doc_path}: {str(e)}")
                continue