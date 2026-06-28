import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listWrongQuestions, getWrongQuestionStats, deleteWrongQuestion } from '../api/wrongQuestions';
import { getCategories } from '../api/interview';

export default function WrongQuestionsPage() {
  const queryClient = useQueryClient();
  const [filterCategory, setFilterCategory] = useState<string>('');
  const [filterMastered, setFilterMastered] = useState<boolean | undefined>(undefined);

  const { data: categoriesData } = useQuery({ queryKey: ['categories'], queryFn: getCategories });
  const { data: statsData } = useQuery({ queryKey: ['wrong-questions-stats'], queryFn: getWrongQuestionStats });
  const { data: questionsData, isLoading } = useQuery({
    queryKey: ['wrong-questions', filterCategory, filterMastered],
    queryFn: () => listWrongQuestions({
      category: filterCategory || undefined,
      mastered: filterMastered,
    }),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteWrongQuestion,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['wrong-questions'] });
      queryClient.invalidateQueries({ queryKey: ['wrong-questions-stats'] });
    },
  });

  const stats = statsData?.data;
  const questions = questionsData?.data || [];
  const categories = categoriesData?.data?.categories || [];
  const masteryRate = stats && stats.total > 0 ? Math.round((stats.mastered / stats.total) * 100) : 0;

  return (
    <div className="max-w-4xl animate-fade-in-up">
      <h2 className="font-serif text-3xl text-ink mb-8">错题本</h2>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-4 gap-5 mb-8">
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-ink-muted mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{stats.total}</p>
            <p className="text-xs text-ink-secondary">总错题</p>
          </div>
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-warning mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{stats.pending}</p>
            <p className="text-xs text-ink-secondary">待复习</p>
          </div>
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-success mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{stats.mastered}</p>
            <p className="text-xs text-ink-secondary">已掌握</p>
          </div>
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-accent mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{masteryRate}%</p>
            <p className="text-xs text-ink-secondary">掌握率</p>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="flex gap-4 mb-6">
        <select
          value={filterCategory}
          onChange={(e) => setFilterCategory(e.target.value)}
          className="px-0 py-2 bg-transparent border-0 border-b border-border text-sm text-ink focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200"
        >
          <option value="">全部领域</option>
          {categories.map((cat: string) => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>
        <select
          value={filterMastered === undefined ? '' : filterMastered ? 'true' : 'false'}
          onChange={(e) => {
            const v = e.target.value;
            setFilterMastered(v === '' ? undefined : v === 'true');
          }}
          className="px-0 py-2 bg-transparent border-0 border-b border-border text-sm text-ink focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200"
        >
          <option value="">全部状态</option>
          <option value="false">待复习</option>
          <option value="true">已掌握</option>
        </select>
      </div>

      {/* Question list */}
      {isLoading ? (
        <p className="text-ink-muted text-sm">加载中...</p>
      ) : questions.length === 0 ? (
        <p className="text-ink-muted text-sm text-center py-12">暂无错题，继续加油</p>
      ) : (
        <div>
          {questions.map((q: any) => (
            <div
              key={q.id}
              className="flex items-start justify-between py-4 border-b border-border-light hover:bg-surface-secondary -mx-2 px-2 rounded transition-colors duration-150"
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-xs px-2 py-0.5 bg-accent-light text-accent rounded-md">{q.category}</span>
                  <span className="text-xs px-2 py-0.5 bg-surface-tertiary text-ink-muted rounded-md">{q.question_type}</span>
                  {q.mastered && <span className="text-xs px-2 py-0.5 bg-success-light text-success rounded-md">已掌握</span>}
                </div>
                <p className="text-sm text-ink leading-relaxed">{q.question_text}</p>
                <p className="text-xs text-ink-muted mt-2 font-mono">
                  复习 {q.review_count} 次 · 连续正确 {q.consecutive_correct} 次
                </p>
              </div>
              <button
                onClick={() => deleteMutation.mutate(q.id)}
                className="text-ink-muted hover:text-error text-xs ml-4 shrink-0 transition-colors duration-150"
              >
                删除
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
