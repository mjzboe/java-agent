import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

export default function LoginPage() {
  const [isRegister, setIsRegister] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const { login, register } = useAuthStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      if (isRegister) {
        await register(username, password);
      } else {
        await login(username, password);
      }
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || '操作失败');
    }
  };

  return (
    <div className="min-h-screen flex">
      {/* Left brand area */}
      <div className="hidden lg:flex flex-1 items-center justify-center relative">
        <div className="text-center">
          <h1 className="font-serif text-5xl text-ink tracking-tight mb-4">
            RAG 面试助手
          </h1>
          <p className="text-ink-secondary text-lg font-light">
            智能面试，精准提升
          </p>
        </div>
        {/* Geometric decorations */}
        <div className="absolute bottom-20 left-20 w-24 h-24 rounded-full border border-border-light" />
        <div className="absolute top-32 right-24 w-16 h-16 rounded-full border border-border-light" />
        <div className="absolute bottom-40 right-32 w-2 h-2 rounded-full bg-border" />
        <div className="absolute top-48 left-40 w-1.5 h-1.5 rounded-full bg-border" />
      </div>

      {/* Right form area */}
      <div className="flex-1 flex items-center justify-center bg-surface">
        <div className="w-80 animate-fade-in-up">
          <h2 className="font-serif text-2xl text-ink mb-8">
            {isRegister ? '创建账号' : '欢迎回来'}
          </h2>

          {error && (
            <div className="mb-6 px-4 py-3 bg-error-light text-error text-sm rounded-md border-l-2 border-error">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm text-ink-secondary mb-2">用户名</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full px-0 py-2 bg-transparent border-0 border-b border-border text-ink text-base focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200 placeholder:text-ink-muted"
                placeholder="至少 3 个字符"
                required
                minLength={3}
              />
            </div>
            <div>
              <label className="block text-sm text-ink-secondary mb-2">密码</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-0 py-2 bg-transparent border-0 border-b border-border text-ink text-base focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200 placeholder:text-ink-muted"
                placeholder="至少 6 个字符"
                required
                minLength={6}
              />
            </div>
            <button
              type="submit"
              className="w-full py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover transition-colors duration-150 mt-2"
            >
              {isRegister ? '注册' : '登录'}
            </button>
          </form>

          <p className="mt-8 text-sm text-ink-muted text-center">
            {isRegister ? '已有账号？' : '没有账号？'}
            <button
              onClick={() => { setIsRegister(!isRegister); setError(''); }}
              className="text-accent hover:text-accent-hover ml-1 transition-colors duration-150"
            >
              {isRegister ? '去登录' : '去注册'}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}
