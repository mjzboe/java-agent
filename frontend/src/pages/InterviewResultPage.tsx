import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getSessionResult } from '../api/interview';

export default function InterviewResultPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const { data: resultData, isLoading } = useQuery({
    queryKey: ['session-result', id],
    queryFn: () => getSessionResult(id!),
    enabled: !!id,
  });

  if (isLoading) return <p className="text-ink-muted">加载中...</p>;

  const result = resultData?.data;
  if (!result) return <p className="text-ink-muted">未找到面试记录</p>;

  return (
    <div className="max-w-[860px] mx-auto animate-fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <h2 className="font-serif text-3xl text-ink">面试结果</h2>
        <button
          onClick={() => navigate('/dashboard')}
          className="text-sm text-ink-muted hover:text-accent transition-colors duration-150"
        >
          返回仪表盘
        </button>
      </div>

      {/* Overview */}
      <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6 mb-8">
        <div className="grid grid-cols-4 gap-6 pb-6 border-b border-border-light">
          <div>
            <p className="font-medium text-ink text-lg mb-1">{result.category}</p>
            <p className="text-xs text-ink-muted">技术领域</p>
          </div>
          <div>
            <p className="font-mono text-3xl text-accent mb-1">{result.score}</p>
            <p className="text-xs text-ink-muted">总分</p>
          </div>
          <div>
            <p className="font-mono text-3xl text-success mb-1">{result.correct_count}/{result.total_questions}</p>
            <p className="text-xs text-ink-muted">正确率</p>
          </div>
          <div>
            <p className="text-sm text-ink-secondary mb-1">{result.completed_at?.slice(0, 10) || '-'}</p>
            <p className="text-xs text-ink-muted">完成日期</p>
          </div>
        </div>
      </div>

      {/* Answer details */}
      <h3 className="text-sm font-medium text-ink mb-5">答题详情</h3>
      <div className="space-y-4">
        {result.answers?.map((a: any, index: number) => (
          <div key={a.id} className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6">
            {/* Question header */}
            <div className="flex items-center gap-2 mb-4">
              <span className="text-xs text-ink-muted font-mono">第 {index + 1} 题</span>
              <span className="text-xs px-2 py-0.5 bg-accent-light text-accent rounded-md">{a.question_type}</span>
              <span className={`text-xs px-2 py-0.5 rounded-md ${
                a.score >= 80 ? 'bg-success-light text-success' : 'bg-error-light text-error'
              }`}>
                {a.score >= 80 ? '正确' : '有误'} - {a.score}分
              </span>
            </div>

            {/* Question text */}
            <p className="text-ink font-medium mb-5 leading-relaxed">{a.question_text}</p>

            {/* Answer comparison */}
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <p className="text-xs text-ink-muted mb-2">你的答案</p>
                <p className="text-sm text-ink-secondary bg-surface-secondary p-3 rounded-md leading-relaxed">{a.user_answer}</p>
              </div>
              <div>
                <p className="text-xs text-ink-muted mb-2">参考答案</p>
                <p className="text-sm text-ink-secondary bg-success-light/50 p-3 rounded-md leading-relaxed">{a.correct_answer}</p>
              </div>
            </div>

            {/* Feedback details */}
            {a.feedback && (
              <div className="space-y-3 pt-4 border-t border-border-light">
                <div className="flex gap-2 text-xs">
                  <span className="bg-surface-secondary px-2.5 py-1 rounded-md font-mono">语义: {a.semantic_score}</span>
                  <span className="bg-surface-secondary px-2.5 py-1 rounded-md font-mono">相似度: {a.similarity_score}</span>
                  <span className="bg-surface-secondary px-2.5 py-1 rounded-md font-mono">关键词: {a.keyword_score}</span>
                </div>
                {a.feedback.brief_feedback && (
                  <p className="text-sm text-ink-secondary leading-relaxed">{a.feedback.brief_feedback}</p>
                )}
                {a.feedback.missing_concepts?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {a.feedback.missing_concepts.map((c: string, i: number) => (
                      <span key={i} className="text-xs px-2.5 py-1 bg-accent-light text-accent rounded-md">{c}</span>
                    ))}
                  </div>
                )}
                {a.feedback.suggestions?.length > 0 && (
                  <ul className="space-y-1.5">
                    {a.feedback.suggestions.map((s: string, i: number) => (
                      <li key={i} className="text-xs text-ink-secondary flex items-start gap-2">
                        <span className="w-1 h-1 rounded-full bg-ink-muted mt-1.5 shrink-0" />
                        {s}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
