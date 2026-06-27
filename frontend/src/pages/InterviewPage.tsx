import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import { getCategories, createSession, getNextQuestion, submitAnswer, completeSession } from '../api/interview';
import { useInterviewStore } from '../stores/interviewStore';

export default function InterviewPage() {
  const navigate = useNavigate();
  const {
    sessionId, category, currentQuestion, lastFeedback,
    questionIndex, setSession, setQuestion, setFeedback, nextQuestion, reset,
  } = useInterviewStore();

  const [answer, setAnswer] = useState('');
  const [showFeedback, setShowFeedback] = useState(false);

  const { data: categoriesData } = useQuery({ queryKey: ['categories'], queryFn: getCategories });

  const createSessionMutation = useMutation({
    mutationFn: (cat: string) => createSession(cat),
    onSuccess: (res) => {
      setSession(res.data.id, res.data.category);
    },
  });

  const nextQuestionMutation = useMutation({
    mutationFn: (sid: string) => getNextQuestion(sid),
    onSuccess: (res) => {
      if (res.data.completed) {
        useInterviewStore.setState({ isCompleted: true });
        return;
      }
      setQuestion(res.data);
      setAnswer('');
      setShowFeedback(false);
    },
  });

  const submitAnswerMutation = useMutation({
    mutationFn: ({ sid, data }: { sid: string; data: any }) => submitAnswer(sid, data),
    onSuccess: (res) => {
      setFeedback(res.data);
      setShowFeedback(true);
    },
  });

  const completeSessionMutation = useMutation({
    mutationFn: (sid: string) => completeSession(sid),
    onSuccess: () => {
      if (sessionId) navigate(`/interview/${sessionId}/result`);
    },
  });

  const handleStart = (cat: string) => {
    createSessionMutation.mutate(cat, {
      onSuccess: (res) => {
        nextQuestionMutation.mutate(res.data.id);
      },
    });
  };

  const handleSubmitAnswer = () => {
    if (!sessionId || !currentQuestion) return;
    submitAnswerMutation.mutate({
      sid: sessionId,
      data: {
        answer,
        question_text: currentQuestion.question_text,
        question_type: currentQuestion.question_type,
        correct_answer: currentQuestion._correct_answer || '',
        is_review: currentQuestion.is_review,
        wrong_question_id: currentQuestion._wrong_question_id,
      },
    });
  };

  const handleNext = () => {
    if (!sessionId) return;
    nextQuestion();
    nextQuestionMutation.mutate(sessionId);
  };

  const handleComplete = () => {
    if (!sessionId) return;
    completeSessionMutation.mutate(sessionId);
  };

  const categories = categoriesData?.data?.categories || [];

  if (!sessionId) {
    return (
      <div className="max-w-2xl mx-auto">
        <h2 className="text-2xl font-bold mb-6">选择技术领域开始面试</h2>
        <div className="grid grid-cols-3 gap-4">
          {categories.map((cat: string) => (
            <button
              key={cat}
              onClick={() => handleStart(cat)}
              disabled={createSessionMutation.isPending}
              className="p-4 bg-white rounded-lg shadow hover:shadow-md hover:bg-blue-50 transition text-left"
            >
              <span className="font-medium">{cat}</span>
            </button>
          ))}
        </div>
      </div>
    );
  }

  if (useInterviewStore.getState().isCompleted || (!currentQuestion && !lastFeedback)) {
    return (
      <div className="max-w-lg mx-auto text-center py-16">
        <h2 className="text-2xl font-bold mb-4">面试完成！</h2>
        <p className="text-gray-600 mb-6">技术领域: {category}</p>
        <button
          onClick={handleComplete}
          disabled={completeSessionMutation.isPending}
          className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
        >
          查看结果
        </button>
        <button
          onClick={() => { reset(); }}
          className="ml-4 px-6 py-2 border rounded-md hover:bg-gray-50"
        >
          重新开始
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-4 flex items-center justify-between">
        <span className="text-sm text-gray-500">
          {category} - 第 {questionIndex + 1} / 10 题
          {currentQuestion?.is_review && <span className="ml-2 text-orange-500">(复习题)</span>}
        </span>
        <button onClick={() => { reset(); }} className="text-sm text-gray-400 hover:text-gray-600">
          退出面试
        </button>
      </div>

      {!showFeedback && currentQuestion && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="mb-2">
            <span className="text-xs px-2 py-1 bg-blue-100 text-blue-700 rounded">
              {currentQuestion.question_type}
            </span>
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

      {showFeedback && lastFeedback && (
        <div className="space-y-4">
          <div className={`p-4 rounded-lg ${lastFeedback.is_correct ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
            <p className="font-semibold text-lg">
              {lastFeedback.is_correct ? '回答正确！' : '回答有误'}
              <span className="ml-2 text-sm font-normal">得分: {lastFeedback.score}/100</span>
            </p>
          </div>

          <div className="bg-white rounded-lg shadow p-6 space-y-3">
            <div>
              <h4 className="font-medium text-gray-700 mb-1">分数构成</h4>
              <div className="grid grid-cols-3 gap-2 text-sm">
                <div className="bg-gray-50 p-2 rounded">语义: {lastFeedback.semantic_score}</div>
                <div className="bg-gray-50 p-2 rounded">相似度: {lastFeedback.similarity_score}</div>
                <div className="bg-gray-50 p-2 rounded">关键词: {lastFeedback.keyword_score}</div>
              </div>
            </div>

            {lastFeedback.brief_feedback && (
              <div>
                <h4 className="font-medium text-gray-700 mb-1">简要反馈</h4>
                <p className="text-gray-600">{lastFeedback.brief_feedback}</p>
              </div>
            )}

            <div>
              <h4 className="font-medium text-gray-700 mb-1">参考答案</h4>
              <p className="text-gray-600 bg-gray-50 p-3 rounded">{lastFeedback.correct_answer}</p>
            </div>

            {lastFeedback.missing_concepts?.length > 0 && (
              <div>
                <h4 className="font-medium text-gray-700 mb-1">遗漏概念</h4>
                <div className="flex flex-wrap gap-1">
                  {lastFeedback.missing_concepts.map((c, i) => (
                    <span key={i} className="text-xs px-2 py-1 bg-yellow-100 text-yellow-700 rounded">{c}</span>
                  ))}
                </div>
              </div>
            )}

            {lastFeedback.suggestions?.length > 0 && (
              <div>
                <h4 className="font-medium text-gray-700 mb-1">改进建议</h4>
                <ul className="list-disc list-inside text-gray-600 text-sm">
                  {lastFeedback.suggestions.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
            )}
          </div>

          <button
            onClick={handleNext}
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
