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

  // Phase 1: Select category
  if (!sessionId) {
    return (
      <div className="max-w-2xl mx-auto animate-fade-in-up">
        <h2 className="font-serif text-3xl text-ink mb-2">选择技术领域</h2>
        <p className="text-ink-secondary text-sm mb-8">选择你想练习的方向，开始一场模拟面试</p>
        <div className="grid grid-cols-3 gap-4">
          {categories.map((cat: string, i: number) => (
            <button
              key={cat}
              onClick={() => handleStart(cat)}
              disabled={createSessionMutation.isPending}
              className={`p-5 bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.08)] hover:-translate-y-0.5 transition-all duration-200 text-left group animate-fade-in-up stagger-${i + 1}`}
            >
              <span className="text-sm font-medium text-ink group-hover:text-accent transition-colors duration-150">{cat}</span>
              <div className="h-px bg-border-light mt-4" />
            </button>
          ))}
        </div>
      </div>
    );
  }

  // Phase 3: Completed
  if (useInterviewStore.getState().isCompleted || (!currentQuestion && !lastFeedback)) {
    return (
      <div className="max-w-lg mx-auto text-center py-20 animate-fade-in-up">
        <h2 className="font-serif text-3xl text-ink mb-3">面试完成！</h2>
        <p className="text-ink-secondary mb-8">技术领域: {category}</p>
        <div className="flex justify-center gap-3">
          <button
            onClick={handleComplete}
            disabled={completeSessionMutation.isPending}
            className="px-6 py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover transition-colors duration-150"
          >
            查看结果
          </button>
          <button
            onClick={() => { reset(); }}
            className="px-6 py-2.5 bg-surface text-ink-secondary border border-border rounded-md text-sm hover:bg-surface-secondary transition-colors duration-150"
          >
            重新开始
          </button>
        </div>
      </div>
    );
  }

  // Phase 2: Answering / Feedback
  return (
    <div className="max-w-[680px] mx-auto animate-fade-in">
      {/* Progress bar */}
      <div className="mb-6 flex items-center gap-4">
        <div className="flex-1 h-[3px] bg-surface-tertiary rounded-full">
          <div
            className="h-[3px] bg-accent rounded-full transition-all duration-500"
            style={{ width: `${((questionIndex) / 10) * 100}%` }}
          />
        </div>
        <span className="text-xs font-mono text-ink-muted shrink-0">{questionIndex + 1} / 10</span>
        {currentQuestion?.is_review && (
          <span className="text-xs text-warning font-medium shrink-0">复习题</span>
        )}
        <button onClick={() => { reset(); }} className="text-xs text-ink-muted hover:text-ink-secondary transition-colors duration-150 shrink-0">
          退出
        </button>
      </div>

      {/* Question card */}
      {!showFeedback && currentQuestion && (
        <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-8 animate-fade-in-up">
          <div className="mb-4">
            <span className="text-xs px-2.5 py-1 bg-accent-light text-accent rounded-md font-medium">
              {currentQuestion.question_type}
            </span>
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
            className="mt-6 w-full py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover disabled:opacity-40 disabled:hover:bg-accent transition-colors duration-150"
          >
            {submitAnswerMutation.isPending ? '提交中...' : '提交答案'}
          </button>
        </div>
      )}

      {/* Feedback */}
      {showFeedback && lastFeedback && (
        <div className="space-y-4 animate-fade-in">
          {/* Score banner */}
          <div className={`px-5 py-4 rounded-lg border-l-[3px] ${
            lastFeedback.is_correct
              ? 'bg-success-light border-l-success'
              : 'bg-error-light border-l-error'
          }`}>
            <p className="font-medium text-ink">
              {lastFeedback.is_correct ? '回答正确！' : '回答有误'}
              <span className="ml-3 text-sm font-mono text-ink-secondary">{lastFeedback.score} / 100</span>
            </p>
          </div>

          {/* Detail card */}
          <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-8 space-y-5">
            {/* Score breakdown */}
            <div>
              <h4 className="text-xs font-medium text-ink-secondary mb-3 uppercase tracking-wider">分数构成</h4>
              <div className="grid grid-cols-3 gap-3">
                <div className="bg-surface-secondary px-3 py-2 rounded-md">
                  <span className="text-xs text-ink-muted">语义</span>
                  <span className="block font-mono text-sm text-ink mt-0.5">{lastFeedback.semantic_score}</span>
                </div>
                <div className="bg-surface-secondary px-3 py-2 rounded-md">
                  <span className="text-xs text-ink-muted">相似度</span>
                  <span className="block font-mono text-sm text-ink mt-0.5">{lastFeedback.similarity_score}</span>
                </div>
                <div className="bg-surface-secondary px-3 py-2 rounded-md">
                  <span className="text-xs text-ink-muted">关键词</span>
                  <span className="block font-mono text-sm text-ink mt-0.5">{lastFeedback.keyword_score}</span>
                </div>
              </div>
            </div>

            {/* Brief feedback */}
            {lastFeedback.brief_feedback && (
              <div>
                <h4 className="text-xs font-medium text-ink-secondary mb-2 uppercase tracking-wider">简要反馈</h4>
                <p className="text-sm text-ink-secondary leading-relaxed">{lastFeedback.brief_feedback}</p>
              </div>
            )}

            {/* Correct answer */}
            <div>
              <h4 className="text-xs font-medium text-ink-secondary mb-2 uppercase tracking-wider">参考答案</h4>
              <p className="text-sm text-ink-secondary bg-surface-secondary p-4 rounded-md leading-relaxed">{lastFeedback.correct_answer}</p>
            </div>

            {/* Missing concepts */}
            {lastFeedback.missing_concepts?.length > 0 && (
              <div>
                <h4 className="text-xs font-medium text-ink-secondary mb-2 uppercase tracking-wider">遗漏概念</h4>
                <div className="flex flex-wrap gap-1.5">
                  {lastFeedback.missing_concepts.map((c, i) => (
                    <span key={i} className="text-xs px-2.5 py-1 bg-accent-light text-accent rounded-md">{c}</span>
                  ))}
                </div>
              </div>
            )}

            {/* Suggestions */}
            {lastFeedback.suggestions?.length > 0 && (
              <div>
                <h4 className="text-xs font-medium text-ink-secondary mb-2 uppercase tracking-wider">改进建议</h4>
                <ul className="space-y-1.5">
                  {lastFeedback.suggestions.map((s, i) => (
                    <li key={i} className="text-sm text-ink-secondary flex items-start gap-2">
                      <span className="w-1 h-1 rounded-full bg-ink-muted mt-2 shrink-0" />
                      {s}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <button
            onClick={handleNext}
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
