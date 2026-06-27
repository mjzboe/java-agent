import client from './client';

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  username: string;
}

export const register = (username: string, password: string) =>
  client.post<AuthResponse>('/auth/register', { username, password });

export const login = (username: string, password: string) =>
  client.post<AuthResponse>('/auth/login', { username, password });

export const getMe = () => client.get('/auth/me');
