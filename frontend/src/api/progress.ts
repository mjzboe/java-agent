import client from './client';

export const getAllProgress = () => client.get('/progress');

export const getCategoryProgress = (category: string) =>
  client.get(`/progress/${category}`);

export const getDashboard = () => client.get('/progress/dashboard/summary');
