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

  if (isLoading) return <p className="text-gray-500">加载中...</p>;

  const result = resultData?.data;
  if (!result) return <p className="text-gray-500">未找到面试记录</p>;

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold">面试结果</h2>
        <button onClick={() => navigate('/dashboard')} className="text-sm text-gray-500 hover:text-gray-700">
          返回仪表盘
        </button>
      </div>

      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <div className="grid grid-cols-4 gap-4">
          <div className="text-center">
            <p className="text-2xl font-bold">{result.category}</p>
            <p className="text-sm text-gray-500">技术领域</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-blue-600">{result.score}</p>
            <p className="text-sm text-gray-500">总分</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-green-600">{result.correct_count}/{result.total_questions}</p>
            <p className="text-sm text-gray-500">正确率</p>
          </div>
          <div className="text-center">
            <p className="text-sm text-gray-600">{result.completed_at?.slice(0, 10) || '-'}</p>
            <p className="text-sm text-gray-500">完成日期</p>
          </div>
        </div>
      </div>

      <h3 className="font-semibold mb-4">答题详情</h3>
      <div className="space-y-4">
        {result.answers?.map((a: any, index: number) => (
          <div key={a.id} className="bg-white rounded-lg shadow p-4">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-sm font-medium text-gray-500">第 {index + 1} 题</span>
              <span className="text-xs px-2 py-0.5 bg-blue-100 text-blue-700 rounded">{a.question_type}</span>
              <span className={`text-xs px-2 py-0.5 rounded ${a.score >= 80 ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                {a.score >= 80 ? '正确' : '有误'} - {a.score}分
              </span>
            </div>
            <p className="font-medium mb-2">{a.question_text}</p>

            <div className="grid grid-cols-2 gap-4 mt-3">
              <div>
                <p className="text-xs text-gray-500 mb-1">你的答案</p>
                <p className="text-sm bg-gray-50 p-2 rounded">{a.user_answer}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500 mb-1">参考答案</p>
                <p className="text-sm bg-green-50 p-2 rounded">{a.correct_answer}</p>
              </div>
            </div>

            {a.feedback && (
              <div className="mt-3 space-y-2">
                <div className="grid grid-cols-3 gap-2 text-xs">
                  <span className="bg-gray-50 px-2 py-1 rounded">语义: {a.semantic_score}</span>
                  <span className="bg-gray-50 px-2 py-1 rounded">相似度: {a.similarity_score}</span>
                  <span className="bg-gray-50 px-2 py-1 rounded">关键词: {a.keyword_score}</span>
                </div>
                {a.feedback.brief_feedback && (
                  <p className="text-sm text-gray-600">{a.feedback.brief_feedback}</p>
                )}
                {a.feedback.missing_concepts?.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {a.feedback.missing_concepts.map((c: string, i: number) => (
                      <span key={i} className="text-xs px-2 py-0.5 bg-yellow-100 text-yellow-700 rounded">{c}</span>
                    ))}
                  </div>
                )}
                {a.feedback.suggestions?.length > 0 && (
                  <ul className="text-xs text-gray-500 list-disc list-inside">
                    {a.feedback.suggestions.map((s: string, i: number) => <li key={i}>{s}</li>)}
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
