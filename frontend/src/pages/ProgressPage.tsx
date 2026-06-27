import { useQuery } from '@tanstack/react-query';
import { getAllProgress } from '../api/progress';

export default function ProgressPage() {
  const { data: progressData, isLoading } = useQuery({
    queryKey: ['all-progress'],
    queryFn: getAllProgress,
  });

  if (isLoading) return <p className="text-gray-500">加载中...</p>;

  const progress = progressData?.data || [];

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">学习进度</h2>

      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="bg-gray-50 border-b">
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">技术领域</th>
              <th className="px-4 py-3 text-center text-sm font-medium text-gray-600">答题数</th>
              <th className="px-4 py-3 text-center text-sm font-medium text-gray-600">正确数</th>
              <th className="px-4 py-3 text-center text-sm font-medium text-gray-600">准确率</th>
              <th className="px-4 py-3 text-center text-sm font-medium text-gray-600">待复习</th>
              <th className="px-4 py-3 text-center text-sm font-medium text-gray-600">已掌握</th>
            </tr>
          </thead>
          <tbody>
            {progress.map((cat: any) => (
              <tr key={cat.category} className="border-b hover:bg-gray-50">
                <td className="px-4 py-3 font-medium">{cat.category}</td>
                <td className="px-4 py-3 text-center">{cat.total_answered}</td>
                <td className="px-4 py-3 text-center">{cat.total_correct}</td>
                <td className="px-4 py-3 text-center">
                  <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                    cat.accuracy_rate >= 80 ? 'bg-green-100 text-green-700' :
                    cat.accuracy_rate >= 50 ? 'bg-yellow-100 text-yellow-700' :
                    cat.total_answered > 0 ? 'bg-red-100 text-red-700' : 'bg-gray-100 text-gray-500'
                  }`}>
                    {cat.total_answered > 0 ? `${Math.round(cat.accuracy_rate * 100)}%` : '-'}
                  </span>
                </td>
                <td className="px-4 py-3 text-center">
                  {cat.wrong_count > 0 ? (
                    <span className="text-orange-500 font-medium">{cat.wrong_count}</span>
                  ) : (
                    <span className="text-gray-400">0</span>
                  )}
                </td>
                <td className="px-4 py-3 text-center">
                  {cat.mastered_count > 0 ? (
                    <span className="text-green-500 font-medium">{cat.mastered_count}</span>
                  ) : (
                    <span className="text-gray-400">0</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
