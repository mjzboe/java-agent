# RAG 面试助手 - 全功能版设计文档

## 概述

将现有 RAG Challenge 获奖方案扩展为完整的 Java 面试智能学习系统，实现面试模拟、错题复习、学习进度管理三大核心功能。采用 FastAPI + React + PostgreSQL 单体全栈架构。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端框架 | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.0 (async) |
| 数据库 | PostgreSQL |
| 数据库迁移 | Alembic |
| LLM 调用 | openai SDK → 讯飞星辰 OpenAI 兼容接口 (GLM-5.1) |
| 前端 | React 18 + TypeScript + Vite |
| UI 组件 | TailwindCSS + shadcn/ui |
| 状态管理 | Zustand |
| 数据请求 | TanStack Query |
| 路由 | React Router v6 |
| RAG 核心 | 复用现有 src/ 模块 |

## 后端架构

### 项目结构

```
RAG/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理（环境变量）
│   │   ├── database.py          # 数据库连接与会话
│   │   ├── models/              # SQLAlchemy ORM 模型
│   │   │   ├── user.py
│   │   │   ├── interview.py
│   │   │   ├── wrong_question.py
│   │   │   └── progress.py
│   │   ├── schemas/             # Pydantic 请求/响应模型
│   │   │   ├── auth.py
│   │   │   ├── interview.py
│   │   │   ├── wrong_question.py
│   │   │   └── progress.py
│   │   ├── api/                 # API 路由
│   │   │   ├── auth.py          # POST /api/auth/register, /api/auth/login
│   │   │   ├── interview.py     # 面试 CRUD + 答题
│   │   │   ├── wrong_questions.py # 错题 CRUD + 复习
│   │   │   └── progress.py      # 进度查询
│   │   └── services/            # 业务逻辑
│   │       ├── rag_service.py   # 封装现有 RAG pipeline
│   │       ├── interview_service.py # 出题逻辑
│   │       ├── evaluation_service.py # 答案评估
│   │       └── review_service.py    # 错题复习策略
│   ├── alembic/                 # 数据库迁移
│   └── requirements.txt
├── frontend/                    # React + Vite
├── src/                         # 现有 RAG 核心代码（保留不动）
├── data/                        # 现有数据（保留）
└── ...
```

### LLM 调用配置

```python
from openai import OpenAI

client = OpenAI(
    api_key=settings.XUNFEI_API_KEY,
    base_url="https://maas-coding-api.cn-huabei-1.xf-yun.com/v2"
)
```

模型名通过配置文件设定，默认 `glm-5.1`，可在讯飞控制台切换。

## 数据模型

### users

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| hashed_password | VARCHAR | NOT NULL | bcrypt 哈希 |
| created_at | TIMESTAMP | DEFAULT NOW | 创建时间 |

### interview_sessions

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| user_id | UUID | FK → users.id | 所属用户 |
| category | VARCHAR(30) | NOT NULL | 技术领域 |
| status | ENUM(in_progress, completed) | NOT NULL | 会话状态 |
| total_questions | INT | DEFAULT 0 | 总题数 |
| correct_count | INT | DEFAULT 0 | 正确数 |
| score | FLOAT | DEFAULT 0 | 总分 |
| started_at | TIMESTAMP | DEFAULT NOW | 开始时间 |
| completed_at | TIMESTAMP | NULL | 完成时间 |

### interview_answers

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| session_id | UUID | FK → interview_sessions.id | 所属会话 |
| question_text | TEXT | NOT NULL | 题目内容 |
| question_type | VARCHAR(20) | NOT NULL | 题型 |
| user_answer | TEXT | NOT NULL | 用户答案 |
| correct_answer | TEXT | NOT NULL | 参考答案 |
| score | FLOAT | NOT NULL | 综合得分 0-100 |
| similarity_score | FLOAT | | 向量相似度分 |
| keyword_score | FLOAT | | 关键词匹配分 |
| semantic_score | FLOAT | | 语义理解分 |
| feedback | JSONB | | LLM 反馈详情 |

### wrong_questions

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| user_id | UUID | FK → users.id | 所属用户 |
| category | VARCHAR(30) | NOT NULL | 技术领域 |
| question_text | TEXT | NOT NULL | 原始题目 |
| question_type | VARCHAR(20) | NOT NULL | 题型 |
| correct_answer | TEXT | NOT NULL | 正确答案 |
| last_user_answer | TEXT | | 最近用户答案 |
| consecutive_correct | INT | DEFAULT 0 | 连续答对次数 |
| review_count | INT | DEFAULT 0 | 复习次数 |
| mastered | BOOLEAN | DEFAULT FALSE | 是否已掌握 |
| source_answer_id | UUID | FK → interview_answers.id | 来源答题记录 |
| created_at | TIMESTAMP | DEFAULT NOW | 首次出错时间 |
| last_reviewed_at | TIMESTAMP | | 最近复习时间 |

### learning_progress

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| user_id | UUID | FK → users.id | 所属用户 |
| category | VARCHAR(30) | NOT NULL | 技术领域 |
| total_answered | INT | DEFAULT 0 | 总答题数 |
| total_correct | INT | DEFAULT 0 | 正确数 |
| wrong_count | INT | DEFAULT 0 | 待掌握错题数 |
| mastered_count | INT | DEFAULT 0 | 已掌握数 |
| accuracy_rate | FLOAT | DEFAULT 0 | 正确率 |
| updated_at | TIMESTAMP | DEFAULT NOW | 更新时间 |

UNIQUE 约束：(user_id, category)

## 核心业务流程

### 1. 智能面试模拟

```
用户选择技术领域
    → 从知识库检索该领域题目（RAG检索，复用现有 retrieval 模块）
    → 扫描用户错题集，选择同类型错题（最多3道）
    → 错题重新表述 + 新题混合（70%新题 + 30%错题）
    → 逐题展示，用户作答
    → 多维度评估：
        - 向量相似度（复用现有 embedding + FAISS）
        - 关键词匹配（从参考答案提取关键词，计算覆盖度）
        - 语义理解（LLM 评估，GLM-5.1）
    → 综合评分 = 0.4×语义 + 0.35×向量 + 0.25×关键词
    → ≥ 80分：下一题 | < 80分：保存错题 + 显示反馈
    → 面试结束 → 生成报告 → 更新学习进度
```

技术领域列表：Java基础、JVM、Spring、MySQL、Redis、并发编程、MyBatis、计算机网络、操作系统、分布式、异常处理、集合框架

出题策略：
- 每次面试 10 道题
- 题型分布：概念性 30%、实现性 20%、对比性 20%、场景性 20%、优缺点 10%
- 如错题不足3道，新题补齐

### 2. 错题复习机制

```
扫描错题集 → 按类型分组
    → 每组选1道代表题 → 重新表述
    → 用户作答 → 评估
    → 答对：consecutive_correct + 1
    → 连续答对3次：mastered = true
    → 答错：consecutive_correct = 0, review_count + 1
```

重新表述策略（由 LLM 动态生成新问法，不使用硬编码模板）：
- 概念题：换问法（"什么是X" → "解释X的核心原理"）
- 对比题：换角度（"A和B的区别" → "在Y场景下选A还是B"）
- 场景题：换场景（"如何处理X" → "遇到Y类似问题怎么解决"）
- 实现题：换切入点（"如何实现X" → "实现X时需要注意哪些关键点"）
- 优缺点题：换方向（"X有什么优缺点" → "X在什么场景下不适用"）

LLM 重新表述时输入：原始题目 + 正确答案 + 题型 + 重新表述指令，输出：新题目文本（不暴露原始题目）。

### 3. 答案评估

一次 LLM 调用完成语义评分 + 反馈生成：

输入：题目 + 参考答案 + 用户答案
输出（结构化 JSON）：
```json
{
  "semantic_score": 75,
  "missing_concepts": ["线程安全", "可见性"],
  "wrong_concepts": ["volatile能保证原子性"],
  "suggestions": ["重点复习volatile的可见性语义，注意它与synchronized的区别"],
  "brief_feedback": "你对volatile的理解基本正确，但遗漏了可见性保证，且误认为volatile能保证原子性"
}
```

向量相似度和关键词匹配在本地计算，不消耗 LLM 调用。

### 4. 学习进度更新

每次面试结束后自动更新：
- total_answered += 本次答题数
- total_correct += 本次正确数
- wrong_count = 该用户该领域未掌握错题数
- mastered_count = 该用户该领域已掌握错题数
- accuracy_rate = total_correct / total_answered

## 前端架构

### 页面路由

| 页面 | 路由 | 功能 |
|------|------|------|
| 登录/注册 | /login | 用户认证 |
| 仪表盘 | /dashboard | 学习概览、快速入口 |
| 面试模拟 | /interview | 选择领域 → 逐题答题 |
| 面试结果 | /interview/:id/result | 单次面试详细报告 |
| 错题本 | /wrong-questions | 按领域浏览错题 |
| 错题复习 | /review | 主动复习模式 |
| 学习进度 | /progress | 各领域掌握度可视化 |

### 关键交互

**面试页面**（单题模式，一题一屏）：
- 题目展示区（上方）
- 答案输入区（中间，textarea）
- 提交/下一题按钮（下方）
- 提交后：显示得分 + 反馈 + 参考答案对比

**仪表盘**：
- 各领域掌握率雷达图
- 今日待复习错题数
- 最近面试记录列表
- 快速开始面试按钮

**前端页面编写使用 frontend-design 技能**

## API 设计

### 认证
- POST /api/auth/register — 注册
- POST /api/auth/login — 登录，返回 JWT

### 面试
- POST /api/interview/sessions — 创建面试会话（选择领域）
- GET /api/interview/sessions/:id — 获取会话详情
- GET /api/interview/sessions/:id/next-question — 获取下一题
- POST /api/interview/sessions/:id/answer — 提交答案
- POST /api/interview/sessions/:id/complete — 结束面试
- GET /api/interview/sessions/:id/result — 获取面试报告
- GET /api/interview/sessions — 历史面试列表

### 错题
- GET /api/wrong-questions — 获取错题列表（支持按领域筛选）
- GET /api/wrong-questions/stats — 错题统计
- POST /api/wrong-questions/review/start — 开始复习
- GET /api/wrong-questions/review/next — 获取下一道复习题
- POST /api/wrong-questions/review/answer — 提交复习答案
- DELETE /api/wrong-questions/:id — 手动删除错题

### 进度
- GET /api/progress — 获取所有领域进度
- GET /api/progress/:category — 获取单个领域进度
- GET /api/progress/dashboard — 仪表盘聚合数据

## 认证方案

JWT Token 认证：
- 登录后返回 access_token（有效期 24h）
- 前端存储在 localStorage
- 所有 API 请求 Header 带 Authorization: Bearer <token>
- FastAPI 用依赖注入校验 token

## 部署

开发环境：
- 后端：`uvicorn backend.app.main:app --reload`
- 前端：`npm run dev`（Vite dev server，代理 API 请求到后端）

生产环境：
- 前端 build 后静态文件由 FastAPI 托管
- 或用 Nginx 反向代理

## 实施分期

### Phase 1：基础框架
- FastAPI 项目搭建 + 数据库模型 + Alembic 迁移
- 用户注册/登录 API
- RAG 服务封装
- React 项目初始化 + 登录页

### Phase 2：面试模拟
- 出题 API + 评估 API
- 面试前端页面
- 评分与反馈展示

### Phase 3：错题与复习
- 错题 CRUD API
- 复习逻辑（重新表述 + 掌握度追踪）
- 错题本 + 复习前端页面

### Phase 4：进度与仪表盘
- 进度统计 API
- 仪表盘前端页面
- 数据可视化（雷达图等）
