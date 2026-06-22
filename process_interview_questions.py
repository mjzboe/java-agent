import os
import re
from collections import defaultdict

# 读取所有 markdown 文件
file_md_dir = r'c:\大模型练习\RAG\file_md'
file_result_dir = r'c:\大模型练习\RAG\file_result'

# 确保结果目录存在
os.makedirs(file_result_dir, exist_ok=True)

# 存储提取的问题和答案
qa_data = defaultdict(list)

# 更精确的关键词映射（从文件名和题目内容提取）
keyword_mapping = {
    'JVM': 'JVM',
    'Java基础': 'Java基础',
    'Java并发': '并发编程',
    'Java异常': '异常处理',
    'Java集合': '集合',
    'MyBatis': 'MyBatis',
    'Spring': 'Spring',
    'mysql': 'MySQL',
    'redis': 'Redis',
    '分布式': '分布式',
    '操作系统': '操作系统',
    '计算机网络': '计算机网络'
}

# 技术主题关键词（用于从题目内容中提取）
technology_keywords = {
    'JVM': ['JVM', '内存模型', '堆区', '栈区', '方法区', 'GC', '垃圾回收', '类加载'],
    'Java基础': ['Java', '面向对象', '封装', '继承', '多态', 'String', '线程', '接口', '抽象类'],
    '并发编程': ['线程', '并发', '同步', '锁', 'volatile', 'synchronized', 'CAS', 'AQS', '线程池'],
    '异常处理': ['异常', 'try', 'catch', 'finally', 'throw', 'throws', 'Exception', 'Error'],
    '集合': ['集合', 'List', 'Set', 'Map', 'HashMap', 'ArrayList', 'ConcurrentHashMap'],
    'MyBatis': ['MyBatis', 'ORM', 'SQL', '映射', '缓存', '延迟加载'],
    'Spring': ['Spring', 'IOC', 'AOP', 'Bean', '依赖注入', '控制反转', '事务'],
    'MySQL': ['MySQL', '数据库', '索引', '事务', '锁', 'InnoDB', 'MyISAM', 'SQL 优化'],
    'Redis': ['Redis', '缓存', '数据结构', '持久化', '集群', '哨兵', '分布式锁'],
    '分布式': ['分布式', 'CAP', 'BASE', '一致性', 'Zookeeper', 'Dubbo', '微服务'],
    '操作系统': ['操作系统', '进程', '线程', '内存管理', '文件系统', 'Linux'],
    '计算机网络': ['网络', 'TCP', 'UDP', 'HTTP', 'HTTPS', '协议', '路由']
}

def extract_keywords_from_title(title, filename_keyword):
    """从标题中提取关键词"""
    # 移除编号和特殊字符
    clean_title = re.sub(r'^#\s*\d+[\u3001\.．]\s*', '', title.strip())
    
    # 首先使用文件级别的关键词（如果有的话）
    if filename_keyword:
        return [filename_keyword]
    
    # 否则尝试从标题内容中匹配技术关键词
    for tech_key, tech_words in technology_keywords.items():
        for word in tech_words:
            if word.lower() in clean_title.lower():
                return [tech_key]
    
    # 如果没有匹配到，返回'其他'
    return ['其他']

def parse_markdown_file(filepath, filename_keyword):
    """解析 markdown 文件，提取问题和答案"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 按问题分割（以 # 开头的标题）
    questions = re.split(r'(?=^#\s*\d+)', content, flags=re.MULTILINE)
    
    for question_block in questions:
        if not question_block.strip():
            continue
        
        # 提取问题标题
        title_match = re.search(r'^#\s*(.+)$', question_block, re.MULTILINE)
        if not title_match:
            continue
        
        title = title_match.group(1).strip()
        
        # 提取答案（标题之后的所有内容）
        answer = re.sub(r'^#\s*.+$', '', question_block, flags=re.MULTILINE).strip()
        
        # 从标题中提取关键词（优先使用文件关键词）
        keywords = extract_keywords_from_title(title, filename_keyword)
        
        # 存储到对应的关键词分类下
        qa_entry = {
            'title': title,
            'answer': answer,
            'source_file': os.path.basename(filepath)
        }
        
        for keyword in keywords:  # 只使用主要的关键词，不再重复添加
            qa_data[keyword].append(qa_entry)

# 处理所有 markdown 文件
for filename in os.listdir(file_md_dir):
    if filename.endswith('.md'):
        filepath = os.path.join(file_md_dir, filename)
        
        # 从文件名中提取关键词
        filename_keyword = None
        for key, value in keyword_mapping.items():
            if key.lower() in filename.lower():
                filename_keyword = value
                break
        
        print(f"处理文件：{filename}, 关键词：{filename_keyword}")
        parse_markdown_file(filepath, filename_keyword)

# 为每个关键词生成单独的文件
for keyword, qa_list in qa_data.items():
    if not qa_list:
        continue
    
    output_file = os.path.join(file_result_dir, f'{keyword}_面试题.md')
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f'# {keyword} 面试题汇总\n\n')
        f.write(f'共收集 {len(qa_list)} 道题目\n\n')
        f.write('=' * 80 + '\n\n')
        
        for i, qa in enumerate(qa_list, 1):
            f.write(f'## {i}. {qa["title"]}\n\n')
            if qa['answer']:
                f.write(f'**答案:**\n{qa["answer"]}\n')
            f.write('\n---\n\n')
    
    print(f'生成文件：{output_file}, 题目数量：{len(qa_list)}')

print('\n处理完成！')
