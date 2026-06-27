import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getDashboard } from '../api/progress';

export default function DashboardPage() {
  const navigate = useNavigate();
  const { data: dashboardData, isLoading } = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
  });

  if (isLoading) return <p className="text-gray-500">加载中...</p>;

  const dashboard = dashboardData?.data;
  if (!dashboard) return <p className="text-gray-500">暂无数据</p>;

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">学习仪表盘</h2>

      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-white p-4 rounded-lg shadow text-center">
          <p className="text-3xl font-bold text-blue-600">{Math.round(dashboard.overall_accuracy * 100)}%</p>
          <p className="text-sm text-gray-500">总体准确率</p>
        </div>
        <div className="bg-white p-4 rounded-lg shadow text-center">
          <p className="text-3xl font-bold text-orange-500">{dashboard.total_pending_reviews}</p>
          <p className="text-sm text-gray-500">待复习错题</p>
        </div>
        <div className="bg-white p-4 rounded-lg shadow text-center">
          <p className="text-3xl font-bold text-green-500">
            {dashboard.categories?.filter((c: any) => c.accuracy_rate >= 80).length || 0}
          </p>
          <p className="text-sm text-gray-500">已掌握领域</p>
        </div>
      </div>

      <div className="flex gap-3 mb-6">
        <button
          onClick={() => navigate('/interview')}
          className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
        >
          开始面试
        </button>
        <button
          onClick={() => navigate('/review')}
          className="px-4 py-2 bg-orange-500 text-white rounded-md hover:bg-orange-600"
        >
          错题复习
        </button>
      </div>

      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h3 className="font-semibold mb-4">各领域掌握情况</h3>
        <div className="space-y-3">
          {dashboard.categories?.map((cat: any) => (
            <div key={cat.category} className="flex items-center gap-3">
              <span className="w-20 text-sm font-medium">{cat.category}</span>
              <div className="flex-1 bg-gray-200 rounded-full h-3">
                <div
                  className={`h-3 rounded-full ${cat.accuracy_rate >= 80 ? 'bg-green-500' : cat.accuracy_rate >= 50 ? 'bg-yellow-500' : 'bg-red-500'}`}
                  style={{ width: `${Math.max(cat.accuracy_rate * 100, 2)}%` }}
                />
              </div>
              <span className="w-24 text-sm text-gray-600">
                {cat.total_answered > 0 ? `${Math.round(cat.accuracy_rate * 100)}%` : '未开始'}
              </span>
              {cat.wrong_count > 0 && (
                <span className="text-xs text-orange-500">{cat.wrong_count} 待复习</span>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="font-semibold mb-4">最近面试</h3>
        {dashboard.recent_sessions?.length === 0 ? (
          <p className="text-gray-500 text-center py-4">暂无面试记录</p>
        ) : (
          <div className="space-y-2">
            {dashboard.recent_sessions?.map((session: any) => (
              <div
                key={session.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded cursor-pointer hover:bg-gray-100"
                onClick={() => navigate(`/interview/${session.id}/result`)}
              >
                <div className="flex items-center gap-3">
                  <span className="text-sm font-medium">{session.category}</span>
                  <span className={`text-xs px-2 py-0.5 rounded ${session.status === 'completed' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>
                    {session.status === 'completed' ? '已完成' : '进行中'}
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-sm text-gray-600">{session.score}分</span>
                  <span className="text-xs text-gray-400">{session.started_at?.slice(0, 10)}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
