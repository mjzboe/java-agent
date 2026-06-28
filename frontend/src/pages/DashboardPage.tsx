import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getDashboard } from '../api/progress';

export default function DashboardPage() {
  const navigate = useNavigate();
  const { data: dashboardData, isLoading } = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
  });

  if (isLoading) return <p className="text-ink-muted">加载中...</p>;

  const dashboard = dashboardData?.data;
  if (!dashboard) return <p className="text-ink-muted">暂无数据</p>;

  const accuracyPercent = Math.round(dashboard.overall_accuracy * 100);
  const masteredCount = dashboard.categories?.filter((c: any) => c.accuracy_rate >= 80).length || 0;

  return (
    <div className="max-w-4xl animate-fade-in-up">
      <h2 className="font-serif text-3xl text-ink mb-1">学习概览</h2>
      <p className="text-ink-secondary text-sm mb-8">你的面试准备进度</p>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-6 mb-8">
        <div className="bg-surface p-6 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.08)] transition-shadow duration-200">
          <div className="w-2.5 h-2.5 rounded-full bg-accent mb-4" />
          <p className="font-mono text-4xl text-ink mb-1">{accuracyPercent}%</p>
          <p className="text-sm text-ink-secondary">总体准确率</p>
        </div>
        <div className="bg-surface p-6 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.08)] transition-shadow duration-200">
          <div className="w-2.5 h-2.5 rounded-full bg-warning mb-4" />
          <p className="font-mono text-4xl text-ink mb-1">{dashboard.total_pending_reviews}</p>
          <p className="text-sm text-ink-secondary">待复习错题</p>
        </div>
        <div className="bg-surface p-6 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.08)] transition-shadow duration-200">
          <div className="w-2.5 h-2.5 rounded-full bg-success mb-4" />
          <p className="font-mono text-4xl text-ink mb-1">{masteredCount}</p>
          <p className="text-sm text-ink-secondary">已掌握领域</p>
        </div>
      </div>

      {/* Quick actions */}
      <div className="flex gap-3 mb-8">
        <button
          onClick={() => navigate('/interview')}
          className="px-5 py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover transition-colors duration-150 flex items-center gap-2"
        >
          开始面试 <span className="text-xs">→</span>
        </button>
        <button
          onClick={() => navigate('/review')}
          className="px-5 py-2.5 bg-surface text-accent border border-accent/20 rounded-md text-sm font-medium hover:bg-accent-light transition-colors duration-150"
        >
          错题复习
        </button>
      </div>

      {/* Category progress */}
      <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6 mb-8">
        <h3 className="text-sm font-medium text-ink mb-5">各领域掌握情况</h3>
        <div className="space-y-4">
          {dashboard.categories?.map((cat: any) => {
            const percent = cat.total_answered > 0 ? Math.round(cat.accuracy_rate * 100) : 0;
            const barColor = cat.accuracy_rate >= 80 ? 'bg-accent-soft' : cat.accuracy_rate >= 50 ? 'bg-warning' : cat.total_answered > 0 ? 'bg-error' : 'bg-border-light';
            return (
              <div key={cat.category} className="flex items-center gap-4">
                <span className="w-24 text-sm font-medium text-ink shrink-0">{cat.category}</span>
                <div className="flex-1 h-1 bg-surface-tertiary rounded-full">
                  <div
                    className={`h-1 rounded-full ${barColor} transition-all duration-500`}
                    style={{ width: `${Math.max(percent, 2)}%` }}
                  />
                </div>
                <span className="w-16 text-sm font-mono text-ink-secondary text-right shrink-0">
                  {cat.total_answered > 0 ? `${percent}%` : '未开始'}
                </span>
                {cat.wrong_count > 0 && (
                  <span className="text-xs text-warning font-medium shrink-0">{cat.wrong_count} 待复习</span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Recent sessions */}
      <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6">
        <h3 className="text-sm font-medium text-ink mb-5">最近面试</h3>
        {dashboard.recent_sessions?.length === 0 ? (
          <p className="text-ink-muted text-sm text-center py-6">暂无面试记录</p>
        ) : (
          <div>
            {dashboard.recent_sessions?.map((session: any) => (
              <div
                key={session.id}
                className="flex items-center justify-between py-3 border-b border-border-light last:border-0 cursor-pointer hover:bg-surface-secondary -mx-2 px-2 rounded transition-colors duration-150"
                onClick={() => navigate(`/interview/${session.id}/result`)}
              >
                <div className="flex items-center gap-3">
                  <span className="text-sm font-medium text-ink">{session.category}</span>
                  <span className={`text-xs px-2 py-0.5 rounded ${
                    session.status === 'completed'
                      ? 'bg-success-light text-success'
                      : 'bg-surface-tertiary text-ink-muted'
                  }`}>
                    {session.status === 'completed' ? '已完成' : '进行中'}
                  </span>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-sm font-mono text-ink-secondary">{session.score}分</span>
                  <span className="text-xs text-ink-muted">{session.started_at?.slice(0, 10)}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
