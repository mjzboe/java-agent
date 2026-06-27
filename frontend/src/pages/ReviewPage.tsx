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

  if (!reviewing) {
    return (
      <div className="max-w-2xl mx-auto">
        <h2 className="text-2xl font-bold mb-6">错题复习</h2>
        <p className="text-gray-600 mb-6">选择要复习的技术领域，系统会重新出题帮你巩固薄弱知识点。</p>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-1">选择领域（可选）</label>
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="w-full px-3 py-2 border rounded-md"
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
          className="w-full py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
        >
          {startReviewMutation.isPending ? '加载中...' : '开始复习'}
        </button>

        {startReviewMutation.isSuccess && totalQuestions === 0 && (
          <p className="mt-4 text-center text-gray-500">没有待复习的错题！</p>
        )}
      </div>
    );
  }

  if (!currentQuestion && !feedback) {
    return (
      <div className="max-w-lg mx-auto text-center py-16">
        <h2 className="text-2xl font-bold mb-4">复习完成！</h2>
        <p className="text-gray-600 mb-6">已完成 {completedCount} / {totalQuestions} 题</p>
        <button onClick={handleFinish} className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700">
          返回
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-4 flex items-center justify-between">
        <span className="text-sm text-gray-500">
          复习进度: {completedCount + 1} / {totalQuestions}
        </span>
        <button onClick={handleFinish} className="text-sm text-gray-400 hover:text-gray-600">退出复习</button>
      </div>

      {!feedback && currentQuestion && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="mb-2 flex items-center gap-2">
            <span className="text-xs px-2 py-0.5 bg-orange-100 text-orange-700 rounded">复习题</span>
            <span className="text-xs px-2 py-0.5 bg-blue-100 text-blue-700 rounded">{currentQuestion.question_type}</span>
            {currentQuestion.is_rephrased && <span className="text-xs text-gray-400">(重新表述)</span>}
          </div>
          <p className="text-lg mb-6">{currentQuestion.question_text}</p>
          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="请输入你的答案..."
            className="w-full h-40 p-3 border rounded-md resize-none"
          />
          <button
            onClick={handleSubmitAnswer}
            disabled={!answer.trim() || submitAnswerMutation.isPending}
            className="mt-4 w-full py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            {submitAnswerMutation.isPending ? '提交中...' : '提交答案'}
          </button>
        </div>
      )}

      {feedback && (
        <div className="space-y-4">
          <div className={`p-4 rounded-lg ${feedback.is_correct ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
            <p className="font-semibold">
              {feedback.is_correct ? '回答正确！' : '回答有误'}
              {feedback.mastered && <span className="ml-2 text-green-600 text-sm">已掌握此题！</span>}
            </p>
            {feedback.consecutive_correct > 0 && (
              <p className="text-sm text-gray-500 mt-1">连续正确: {feedback.consecutive_correct}/3</p>
            )}
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h4 className="font-medium text-gray-700 mb-2">参考答案</h4>
            <p className="text-gray-600 bg-gray-50 p-3 rounded">{feedback.correct_answer}</p>
          </div>

          <button
            onClick={handleNextQuestion}
            disabled={nextQuestionMutation.isPending}
            className="w-full py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            {nextQuestionMutation.isPending ? '加载中...' : '下一题'}
          </button>
        </div>
      )}
    </div>
  );
}
