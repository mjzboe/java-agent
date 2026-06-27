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

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">错题本</h2>

      {stats && (
        <div className="grid grid-cols-4 gap-4 mb-6">
          <div className="bg-white p-4 rounded-lg shadow text-center">
            <p className="text-2xl font-bold">{stats.total}</p>
            <p className="text-sm text-gray-500">总错题</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow text-center">
            <p className="text-2xl font-bold text-orange-500">{stats.pending}</p>
            <p className="text-sm text-gray-500">待复习</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow text-center">
            <p className="text-2xl font-bold text-green-500">{stats.mastered}</p>
            <p className="text-sm text-gray-500">已掌握</p>
          </div>
          <div className="bg-white p-4 rounded-lg shadow text-center">
            <p className="text-2xl font-bold text-blue-500">
              {stats.total > 0 ? Math.round((stats.mastered / stats.total) * 100) : 0}%
            </p>
            <p className="text-sm text-gray-500">掌握率</p>
          </div>
        </div>
      )}

      <div className="flex gap-4 mb-4">
        <select
          value={filterCategory}
          onChange={(e) => setFilterCategory(e.target.value)}
          className="px-3 py-2 border rounded-md"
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
          className="px-3 py-2 border rounded-md"
        >
          <option value="">全部状态</option>
          <option value="false">待复习</option>
          <option value="true">已掌握</option>
        </select>
      </div>

      {isLoading ? (
        <p className="text-gray-500">加载中...</p>
      ) : questions.length === 0 ? (
        <p className="text-gray-500 py-8 text-center">暂无错题</p>
      ) : (
        <div className="space-y-3">
          {questions.map((q: any) => (
            <div key={q.id} className="bg-white p-4 rounded-lg shadow flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs px-2 py-0.5 bg-blue-100 text-blue-700 rounded">{q.category}</span>
                  <span className="text-xs px-2 py-0.5 bg-gray-100 text-gray-600 rounded">{q.question_type}</span>
                  {q.mastered && <span className="text-xs px-2 py-0.5 bg-green-100 text-green-700 rounded">已掌握</span>}
                </div>
                <p className="text-gray-800">{q.question_text}</p>
                <div className="mt-2 text-xs text-gray-500">
                  复习 {q.review_count} 次 | 连续正确 {q.consecutive_correct} 次
                </div>
              </div>
              <button
                onClick={() => deleteMutation.mutate(q.id)}
                className="text-red-400 hover:text-red-600 text-sm ml-4"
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
