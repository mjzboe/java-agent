import { useQuery } from '@tanstack/react-query';
import { getAllProgress } from '../api/progress';

export default function ProgressPage() {
  const { data: progressData, isLoading } = useQuery({
    queryKey: ['all-progress'],
    queryFn: getAllProgress,
  });

  if (isLoading) return <p className="text-ink-muted text-sm">加载中...</p>;

  const progress = progressData?.data || [];

  return (
    <div className="max-w-4xl animate-fade-in-up">
      <h2 className="font-serif text-3xl text-ink mb-8">学习进度</h2>

      {progress.length === 0 ? (
        <p className="text-ink-muted text-sm text-center py-12">暂无学习数据</p>
      ) : (
        <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] overflow-hidden">
          {/* Table header */}
          <div className="grid grid-cols-6 gap-4 px-6 py-3 border-b border-border">
            <span className="text-xs text-ink-muted font-medium">技术领域</span>
            <span className="text-xs text-ink-muted font-medium text-center">答题数</span>
            <span className="text-xs text-ink-muted font-medium text-center">正确数</span>
            <span className="text-xs text-ink-muted font-medium text-center">准确率</span>
            <span className="text-xs text-ink-muted font-medium text-center">待复习</span>
            <span className="text-xs text-ink-muted font-medium text-center">已掌握</span>
          </div>

          {/* Table rows */}
          {progress.map((cat: any) => {
            const accuracyPercent = cat.total_answered > 0 ? Math.round(cat.accuracy_rate * 100) : 0;
            const accuracyClass = cat.accuracy_rate >= 80
              ? 'bg-accent-light text-accent'
              : cat.accuracy_rate >= 50
                ? 'bg-warning-light text-warning'
                : cat.total_answered > 0
                  ? 'bg-error-light text-error'
                  : 'bg-surface-tertiary text-ink-muted';

            return (
              <div
                key={cat.category}
                className="grid grid-cols-6 gap-4 px-6 py-4 border-b border-border-light last:border-0 hover:bg-surface-secondary transition-colors duration-150"
              >
                <span className="text-sm font-medium text-ink">{cat.category}</span>
                <span className="text-sm font-mono text-ink-secondary text-center">{cat.total_answered}</span>
                <span className="text-sm font-mono text-ink-secondary text-center">{cat.total_correct}</span>
                <span className="text-center">
                  <span className={`text-xs px-2 py-0.5 rounded-md font-mono font-medium ${accuracyClass}`}>
                    {cat.total_answered > 0 ? `${accuracyPercent}%` : '-'}
                  </span>
                </span>
                <span className="text-center">
                  {cat.wrong_count > 0 ? (
                    <span className="text-sm text-warning font-medium font-mono">{cat.wrong_count}</span>
                  ) : (
                    <span className="text-sm text-ink-muted font-mono">0</span>
                  )}
                </span>
                <span className="text-center">
                  {cat.mastered_count > 0 ? (
                    <span className="text-sm text-success font-medium font-mono">{cat.mastered_count}</span>
                  ) : (
                    <span className="text-sm text-ink-muted font-mono">0</span>
                  )}
                </span>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
