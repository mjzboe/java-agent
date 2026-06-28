import { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { startReview, getNextReviewQuestion, submitReviewAnswer } from '../api/wrongQuestions';
import { getCategories } from '../api/interview';

interface ReviewQuestion {
  wrong_question_id: string;
  question_text: string;
  question_type: string;
  is_rephrased: boolean;
  _correct_answer?: string;
}

export default function ReviewPage() {
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [reviewing, setReviewing] = useState(false);
  const [currentQuestion, setCurrentQuestion] = useState<ReviewQuestion | null>(null);
  const [answer, setAnswer] = useState('');
  const [feedback, setFeedback] = useState<any>(null);
  const [totalQuestions, setTotalQuestions] = useState(0);
  const [completedCount, setCompletedCount] = useState(0);

  const { data: categoriesData } = useQuery({ queryKey: ['categories'], queryFn: getCategories });

  const startReviewMutation = useMutation({
    mutationFn: (category?: string) => startReview(category || undefined),
    onSuccess: (res) => {
      const data = res.data;
      if (data.total === 0) return;
      setTotalQuestions(data.total);
      setCompletedCount(0);
      setReviewing(true);
      loadNextQuestion();
    },
  });

  const nextQuestionMutation = useMutation({
    mutationFn: (category?: string) => getNextReviewQuestion(category || undefined),
    onSuccess: (res) => {
      const data = res.data;
      if (data.completed) {
        setCurrentQuestion(null);
        return;
      }
      setCurrentQuestion(data);
      setAnswer('');
      setFeedback(null);
    },
  });

  const submitAnswerMutation = useMutation({
    mutationFn: ({ id, ans }: { id: string; ans: string }) => submitReviewAnswer(id, ans),
    onSuccess: (res) => {
      setFeedback(res.data);
    },
  });

  const loadNextQuestion = () => {
    nextQuestionMutation.mutate(selectedCategory || undefined);
  };

  const handleSubmitAnswer = () => {
    if (!currentQuestion || !answer.trim()) return;
    submitAnswerMutation.mutate({
      id: currentQuestion.wrong_question_id,
      ans: answer,
    });
  };

  const handleNextQuestion = () => {
    setCompletedCount((c) => c + 1);
    loadNextQuestion();
  };

  const handleFinish = () => {
    setReviewing(false);
    setCurrentQuestion(null);
    setFeedback(null);
    setCompletedCount(0);
  };

  const categories = categoriesData?.data?.categories || [];

  // Phase 1: Select
  if (!reviewing) {
    return (
      <div className="max-w-2xl mx-auto animate-fade-in-up">
        <h2 className="font-serif text-3xl text-ink mb-2">错题复习</h2>
        <p className="text-ink-secondary text-sm mb-8">系统会重新出题帮你巩固薄弱知识点</p>

        <div className="mb-6">
          <label className="block text-sm text-ink-secondary mb-2">选择领域（可选）</label>
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="w-full px-0 py-2 bg-transparent border-0 border-b border-border text-ink text-sm focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200"
          >
            <option value="">全部领域</option>
            {categories.map((cat: string) => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>
        </div>

        <button
          onClick={() => startReviewMutation.mutate(selectedCategory || undefined)}
          disabled={startReviewMutation.isPending}
          className="w-full py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover disabled:opacity-40 transition-colors duration-150"
        >
          {startReviewMutation.isPending ? '加载中...' : '开始复习'}
        </button>

        {startReviewMutation.isSuccess && totalQuestions === 0 && (
          <p className="mt-6 text-center text-ink-muted text-sm">没有待复习的错题，做得好！</p>
        )}
      </div>
    );
  }

  // Phase 3: Completed
  if (!currentQuestion && !feedback) {
    return (
      <div className="max-w-lg mx-auto text-center py-20 animate-fade-in-up">
        <h2 className="font-serif text-3xl text-ink mb-3">复习完成！</h2>
        <p className="text-ink-secondary mb-8">已完成 {completedCount} / {totalQuestions} 题</p>
        <button
          onClick={handleFinish}
          className="px-6 py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover transition-colors duration-150"
        >
          返回
        </button>
      </div>
    );
  }

  // Phase 2: Answering / Feedback
  return (
    <div className="max-w-[680px] mx-auto animate-fade-in">
      {/* Progress */}
      <div className="mb-6 flex items-center gap-4">
        <span className="text-xs font-mono text-ink-muted">
          复习进度: {completedCount + 1} / {totalQuestions}
        </span>
        <div className="flex-1" />
        <button
          onClick={handleFinish}
          className="text-xs text-ink-muted hover:text-ink-secondary transition-colors duration-150"
        >
          退出复习
        </button>
      </div>

      {/* Question */}
      {!feedback && currentQuestion && (
        <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-8 animate-fade-in-up">
          <div className="mb-4 flex items-center gap-2">
            <span className="text-xs px-2.5 py-1 bg-warning-light text-warning rounded-md font-medium">复习题</span>
            <span className="text-xs px-2.5 py-1 bg-accent-light text-accent rounded-md font-medium">{currentQuestion.question_type}</span>
            {currentQuestion.is_rephrased && (
              <span className="text-xs text-ink-muted">(重新表述)</span>
            )}
          </div>
          <p className="text-lg text-ink leading-relaxed mb-8">{currentQuestion.question_text}</p>
          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="请输入你的答案..."
            className="w-full min-h-[160px] p-0 bg-transparent border-0 border-b border-border text-ink text-base leading-relaxed resize-none focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200 placeholder:text-ink-muted"
          />
          <button
            onClick={handleSubmitAnswer}
            disabled={!answer.trim() || submitAnswerMutation.isPending}
            className="mt-6 w-full py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover disabled:opacity-40 transition-colors duration-150"
          >
            {submitAnswerMutation.isPending ? '提交中...' : '提交答案'}
          </button>
        </div>
      )}

      {/* Feedback */}
      {feedback && (
        <div className="space-y-4 animate-fade-in">
          {/* Score banner */}
          <div className={`px-5 py-4 rounded-lg border-l-[3px] ${
            feedback.is_correct
              ? 'bg-success-light border-l-success'
              : 'bg-error-light border-l-error'
          }`}>
            <p className="font-medium text-ink">
              {feedback.is_correct ? '回答正确！' : '回答有误'}
              {feedback.mastered && (
                <span className="ml-3 text-sm text-success">已掌握此题！</span>
              )}
            </p>
            {feedback.consecutive_correct > 0 && (
              <p className="text-xs text-ink-muted mt-1 font-mono">连续正确: {feedback.consecutive_correct}/3</p>
            )}
          </div>

          {/* Correct answer */}
          <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6">
            <h4 className="text-xs font-medium text-ink-secondary mb-2 uppercase tracking-wider">参考答案</h4>
            <p className="text-sm text-ink-secondary bg-surface-secondary p-4 rounded-md leading-relaxed">{feedback.correct_answer}</p>
          </div>

          <button
            onClick={handleNextQuestion}
            disabled={nextQuestionMutation.isPending}
            className="w-full py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover transition-colors duration-150"
          >
            {nextQuestionMutation.isPending ? '加载中...' : '下一题'}
          </button>
        </div>
      )}
    </div>
  );
}
