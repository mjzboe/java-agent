import client from './client';

export const getCategories = () => client.get('/interview/categories');

export const createSession = (category: string) =>
  client.post('/interview/sessions', { category });

export const getNextQuestion = (sessionId: string) =>
  client.get(`/interview/sessions/${sessionId}/next-question`);

export const submitAnswer = (
  sessionId: string,
  data: { answer: string; question_text: string; question_type: string; correct_answer: string; is_review: boolean; wrong_question_id?: string }
) => client.post(`/interview/sessions/${sessionId}/answer`, data);

export const completeSession = (sessionId: string) =>
  client.post(`/interview/sessions/${sessionId}/complete`);

export const getSessionResult = (sessionId: string) =>
  client.get(`/interview/sessions/${sessionId}/result`);

export const listSessions = () => client.get('/interview/sessions');
