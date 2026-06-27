import { create } from 'zustand';

interface Question {
  question_text: string;
  question_type: string;
  is_review: boolean;
  _wrong_question_id?: string;
  _correct_answer?: string;
}

interface AnswerFeedback {
  score: number;
  similarity_score: number;
  keyword_score: number;
  semantic_score: number;
  is_correct: boolean;
  brief_feedback: string;
  missing_concepts: string[];
  wrong_concepts: string[];
  suggestions: string[];
  correct_answer: string;
}

interface InterviewState {
  sessionId: string | null;
  category: string | null;
  currentQuestion: Question | null;
  lastFeedback: AnswerFeedback | null;
  questionIndex: number;
  isCompleted: boolean;
  setSession: (sessionId: string, category: string) => void;
  setQuestion: (question: Question) => void;
  setFeedback: (feedback: AnswerFeedback) => void;
  nextQuestion: () => void;
  reset: () => void;
}

export const useInterviewStore = create<InterviewState>((set) => ({
  sessionId: null,
  category: null,
  currentQuestion: null,
  lastFeedback: null,
  questionIndex: 0,
  isCompleted: false,

  setSession: (sessionId, category) => set({ sessionId, category, questionIndex: 0, isCompleted: false }),
  setQuestion: (question) => set({ currentQuestion: question, lastFeedback: null }),
  setFeedback: (feedback) => set({ lastFeedback: feedback }),
  nextQuestion: () => set((s) => ({ questionIndex: s.questionIndex + 1, currentQuestion: null, lastFeedback: null })),
  reset: () => set({ sessionId: null, category: null, currentQuestion: null, lastFeedback: null, questionIndex: 0, isCompleted: false }),
}));
