import client from './client';

export const listWrongQuestions = (params?: { category?: string; mastered?: boolean }) =>
  client.get('/wrong-questions', { params });

export const getWrongQuestionStats = () => client.get('/wrong-questions/stats');

export const startReview = (category?: string) =>
  client.post('/wrong-questions/review/start', null, { params: { category } });

export const getNextReviewQuestion = (category?: string) =>
  client.get('/wrong-questions/review/next', { params: { category } });

export const submitReviewAnswer = (wrongQuestionId: string, answer: string) =>
  client.post('/wrong-questions/review/answer', { answer }, { params: { wrong_question_id: wrongQuestionId } });

export const deleteWrongQuestion = (id: string) =>
  client.delete(`/wrong-questions/${id}`);
