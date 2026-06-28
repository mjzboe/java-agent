# UI 重设计「墨白」方案 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 RAG 面试助手全部 7 个页面从默认模板风格重设计为极简精致的「墨白」风格

**Architecture:** 保留现有 React + Zustand + React Query 架构不变，仅重写 JSX 和样式。通过 CSS 变量建立设计 token 系统，通过 Google Fonts CDN 加载字体，所有动效用纯 CSS transition/animation 实现。每个页面逐个重写，保持功能逻辑不变。

**Tech Stack:** React 19, Tailwind CSS v4, Zustand, React Query, Google Fonts (Instrument Serif, DM Sans, JetBrains Mono)

---

## 文件结构

| 操作 | 文件 | 职责 |
|------|------|------|
| 修改 | `frontend/index.html` | 添加 Google Fonts 链接、更新 title |
| 修改 | `frontend/src/index.css` | 设计 token CSS 变量、全局样式、动画 keyframes |
| 修改 | `frontend/src/components/Layout.tsx` | 侧边栏重设计 |
| 修改 | `frontend/src/pages/LoginPage.tsx` | 登录页重设计 |
| 修改 | `frontend/src/pages/DashboardPage.tsx` | 仪表盘重设计 |
| 修改 | `frontend/src/pages/InterviewPage.tsx` | 面试模拟重设计 |
| 修改 | `frontend/src/pages/InterviewResultPage.tsx` | 面试结果重设计 |
| 修改 | `frontend/src/pages/WrongQuestionsPage.tsx` | 错题本重设计 |
| 修改 | `frontend/src/pages/ReviewPage.tsx` | 错题复习重设计 |
| 修改 | `frontend/src/pages/ProgressPage.tsx` | 学习进度重设计 |

不修改的文件：`App.tsx`, `main.tsx`, `ProtectedRoute.tsx`, `stores/*`, `api/*` — 逻辑层保持不变。

---

### Task 1: 设计基础 — 字体加载与 CSS 变量

**Files:**
- Modify: `frontend/index.html`
- Modify: `frontend/src/index.css`

- [ ] **Step 1: 在 index.html 中添加 Google Fonts 链接和更新 title**

将 `<head>` 内容更新为：

```html
<head>
  <meta charset="UTF-8" />
  <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RAG 面试助手</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet" />
</head>
```

- [ ] **Step 2: 在 index.css 中建立设计 token 和全局样式**

将 `frontend/src/index.css` 完整替换为：

```css
@import "tailwindcss";

@theme {
  --color-ink: #111827;
  --color-ink-secondary: #6B7280;
  --color-ink-muted: #9CA3AF;
  --color-accent: #4F46E5;
  --color-accent-hover: #4338CA;
  --color-accent-light: #EEF2FF;
  --color-accent-soft: #818CF8;
  --color-success: #10B981;
  --color-success-light: #ECFDF5;
  --color-error: #EF4444;
  --color-error-light: #FEF2F2;
  --color-warning: #F59E0B;
  --color-warning-light: #FEF3C7;
  --color-surface: #FFFFFF;
  --color-surface-secondary: #F9FAFB;
  --color-surface-tertiary: #F3F4F6;
  --color-border: #E5E7EB;
  --color-border-light: #F3F4F6;

  --font-serif: 'Instrument Serif', Georgia, serif;
  --font-sans: 'DM Sans', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, monospace;
}

* {
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

body {
  font-family: var(--font-sans);
  color: var(--color-ink);
  background: var(--color-surface);
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideInLeft {
  from {
    opacity: 0;
    transform: translateX(-12px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.animate-fade-in-up {
  animation: fadeInUp 300ms ease-out both;
}

.animate-fade-in {
  animation: fadeIn 200ms ease both;
}

.animate-slide-in-left {
  animation: slideInLeft 250ms ease-out both;
}

.stagger-1 { animation-delay: 50ms; }
.stagger-2 { animation-delay: 100ms; }
.stagger-3 { animation-delay: 150ms; }
.stagger-4 { animation-delay: 200ms; }
.stagger-5 { animation-delay: 250ms; }
.stagger-6 { animation-delay: 300ms; }
```

- [ ] **Step 3: 启动 dev server 验证字体加载**

Run: `cd frontend && npm run dev`

在浏览器中打开页面，打开 DevTools Network 面板确认 3 个字体文件成功加载（Status 200）。

- [ ] **Step 4: Commit**

```bash
git add frontend/index.html frontend/src/index.css
git commit -m "feat(ui): add design tokens, fonts, and animation keyframes for MoBai theme"
```

---

### Task 2: 侧边栏重设计

**Files:**
- Modify: `frontend/src/components/Layout.tsx`

- [ ] **Step 1: 重写 Layout.tsx**

将 `frontend/src/components/Layout.tsx` 完整替换为：

```tsx
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

const navItems = [
  { to: '/dashboard', label: '仪表盘', icon: '◉' },
  { to: '/interview', label: '面试模拟', icon: '◈' },
  { to: '/wrong-questions', label: '错题本', icon: '◎' },
  { to: '/review', label: '错题复习', icon: '◆' },
  { to: '/progress', label: '学习进度', icon: '◇' },
];

export default function Layout() {
  const { username, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen flex">
      <aside className="w-60 bg-surface flex flex-col border-r border-border shrink-0">
        <div className="px-6 pt-8 pb-6">
          <h1 className="font-serif text-xl text-ink tracking-tight">RAG 面试助手</h1>
        </div>
        <div className="h-px bg-border mx-4" />

        <nav className="flex-1 px-3 pt-4 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all duration-150 ${
                  isActive
                    ? 'text-accent bg-accent-light font-medium'
                    : 'text-ink-secondary hover:bg-surface-tertiary'
                }`
              }
            >
              <span className="text-xs opacity-60">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="h-px bg-border mx-4" />
        <div className="px-6 py-4">
          <p className="text-sm text-ink-muted mb-2">{username}</p>
          <button
            onClick={handleLogout}
            className="text-sm text-ink-muted hover:text-ink transition-colors duration-150"
          >
            退出登录
          </button>
        </div>
      </aside>

      <main className="flex-1 bg-surface-secondary overflow-auto">
        <div className="p-8 animate-fade-in">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
```

- [ ] **Step 2: 验证侧边栏渲染**

在浏览器中登录后检查：
- 侧边栏白底，右侧细分割线
- 导航项默认灰色，激活态靛蓝文字 + 淡底色
- Hover 有淡灰底色
- 底部用户名和退出按钮

- [ ] **Step 3: Commit**

```bash
git add frontend/src/components/Layout.tsx
git commit -m "feat(ui): redesign sidebar with MoBai minimal style"
```

---

### Task 3: 登录页重设计

**Files:**
- Modify: `frontend/src/pages/LoginPage.tsx`

- [ ] **Step 1: 重写 LoginPage.tsx**

将 `frontend/src/pages/LoginPage.tsx` 完整替换为：

```tsx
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
```

- [ ] **Step 2: 验证登录页**

在浏览器中访问 `/login`：
- 左侧品牌区显示大标题 + 副标题 + 几何装饰
- 右侧表单区底线式输入框
- Focus 时底线变靛蓝
- 切换登录/注册正常工作

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/LoginPage.tsx
git commit -m "feat(ui): redesign login page with split layout and underline inputs"
```

---

### Task 4: 仪表盘重设计

**Files:**
- Modify: `frontend/src/pages/DashboardPage.tsx`

- [ ] **Step 1: 重写 DashboardPage.tsx**

将 `frontend/src/pages/DashboardPage.tsx` 完整替换为：

```tsx
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getDashboard } from '../api/progress';

export default function DashboardPage() {
  const navigate = useNavigate();
  const { data: dashboardData, isLoading } = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
  });

  if (isLoading) return <p className="text-ink-muted">加载中...</p>;

  const dashboard = dashboardData?.data;
  if (!dashboard) return <p className="text-ink-muted">暂无数据</p>;

  const accuracyPercent = Math.round(dashboard.overall_accuracy * 100);
  const masteredCount = dashboard.categories?.filter((c: any) => c.accuracy_rate >= 80).length || 0;

  return (
    <div className="max-w-4xl animate-fade-in-up">
      <h2 className="font-serif text-3xl text-ink mb-1">学习概览</h2>
      <p className="text-ink-secondary text-sm mb-8">你的面试准备进度</p>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-6 mb-8">
        <div className="bg-surface p-6 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.08)] transition-shadow duration-200">
          <div className="w-2.5 h-2.5 rounded-full bg-accent mb-4" />
          <p className="font-mono text-4xl text-ink mb-1">{accuracyPercent}%</p>
          <p className="text-sm text-ink-secondary">总体准确率</p>
        </div>
        <div className="bg-surface p-6 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.08)] transition-shadow duration-200">
          <div className="w-2.5 h-2.5 rounded-full bg-warning mb-4" />
          <p className="font-mono text-4xl text-ink mb-1">{dashboard.total_pending_reviews}</p>
          <p className="text-sm text-ink-secondary">待复习错题</p>
        </div>
        <div className="bg-surface p-6 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] hover:shadow-[0_4px_12px_rgba(0,0,0,0.08)] transition-shadow duration-200">
          <div className="w-2.5 h-2.5 rounded-full bg-success mb-4" />
          <p className="font-mono text-4xl text-ink mb-1">{masteredCount}</p>
          <p className="text-sm text-ink-secondary">已掌握领域</p>
        </div>
      </div>

      {/* Quick actions */}
      <div className="flex gap-3 mb-8">
        <button
          onClick={() => navigate('/interview')}
          className="px-5 py-2.5 bg-accent text-white rounded-md text-sm font-medium hover:bg-accent-hover transition-colors duration-150 flex items-center gap-2"
        >
          开始面试 <span className="text-xs">→</span>
        </button>
        <button
          onClick={() => navigate('/review')}
          className="px-5 py-2.5 bg-surface text-accent border border-accent/20 rounded-md text-sm font-medium hover:bg-accent-light transition-colors duration-150"
        >
          错题复习
        </button>
      </div>

      {/* Category progress */}
      <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6 mb-8">
        <h3 className="text-sm font-medium text-ink mb-5">各领域掌握情况</h3>
        <div className="space-y-4">
          {dashboard.categories?.map((cat: any) => {
            const percent = cat.total_answered > 0 ? Math.round(cat.accuracy_rate * 100) : 0;
            const barColor = cat.accuracy_rate >= 80 ? 'bg-accent-soft' : cat.accuracy_rate >= 50 ? 'bg-warning' : cat.total_answered > 0 ? 'bg-error' : 'bg-border-light';
            return (
              <div key={cat.category} className="flex items-center gap-4">
                <span className="w-24 text-sm font-medium text-ink shrink-0">{cat.category}</span>
                <div className="flex-1 h-1 bg-surface-tertiary rounded-full">
                  <div
                    className={`h-1 rounded-full ${barColor} transition-all duration-500`}
                    style={{ width: `${Math.max(percent, 2)}%` }}
                  />
                </div>
                <span className="w-16 text-sm font-mono text-ink-secondary text-right shrink-0">
                  {cat.total_answered > 0 ? `${percent}%` : '未开始'}
                </span>
                {cat.wrong_count > 0 && (
                  <span className="text-xs text-warning font-medium shrink-0">{cat.wrong_count} 待复习</span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Recent sessions */}
      <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6">
        <h3 className="text-sm font-medium text-ink mb-5">最近面试</h3>
        {dashboard.recent_sessions?.length === 0 ? (
          <p className="text-ink-muted text-sm text-center py-6">暂无面试记录</p>
        ) : (
          <div>
            {dashboard.recent_sessions?.map((session: any) => (
              <div
                key={session.id}
                className="flex items-center justify-between py-3 border-b border-border-light last:border-0 cursor-pointer hover:bg-surface-secondary -mx-2 px-2 rounded transition-colors duration-150"
                onClick={() => navigate(`/interview/${session.id}/result`)}
              >
                <div className="flex items-center gap-3">
                  <span className="text-sm font-medium text-ink">{session.category}</span>
                  <span className={`text-xs px-2 py-0.5 rounded ${
                    session.status === 'completed'
                      ? 'bg-success-light text-success'
                      : 'bg-surface-tertiary text-ink-muted'
                  }`}>
                    {session.status === 'completed' ? '已完成' : '进行中'}
                  </span>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-sm font-mono text-ink-secondary">{session.score}分</span>
                  <span className="text-xs text-ink-muted">{session.started_at?.slice(0, 10)}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: 验证仪表盘**

登录后检查：
- 标题用 Instrument Serif，副标题灰色
- 3 个统计卡有彩色圆点 + 大号 mono 数字
- 进度条极细，颜色按准确率变化
- 最近面试列表行间细线分隔

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/DashboardPage.tsx
git commit -m "feat(ui): redesign dashboard with stat cards and progress bars"
```

---

### Task 5: 面试模拟页重设计

**Files:**
- Modify: `frontend/src/pages/InterviewPage.tsx`

- [ ] **Step 1: 重写 InterviewPage.tsx**

将 `frontend/src/pages/InterviewPage.tsx` 完整替换为：

```tsx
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
```

- [ ] **Step 2: 验证面试页**

选择领域 → 答题 → 提交 → 查看反馈 → 下一题，全流程检查：
- 进度条细线，靛蓝填充
- 题型标签淡靛蓝底
- textarea 底线样式
- 反馈横幅左侧竖线
- 分数构成 3 列小卡

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/InterviewPage.tsx
git commit -m "feat(ui): redesign interview page with progress bar and feedback cards"
```

---

### Task 6: 面试结果页重设计

**Files:**
- Modify: `frontend/src/pages/InterviewResultPage.tsx`

- [ ] **Step 1: 重写 InterviewResultPage.tsx**

将 `frontend/src/pages/InterviewResultPage.tsx` 完整替换为：

```tsx
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getSessionResult } from '../api/interview';

export default function InterviewResultPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const { data: resultData, isLoading } = useQuery({
    queryKey: ['session-result', id],
    queryFn: () => getSessionResult(id!),
    enabled: !!id,
  });

  if (isLoading) return <p className="text-ink-muted">加载中...</p>;

  const result = resultData?.data;
  if (!result) return <p className="text-ink-muted">未找到面试记录</p>;

  return (
    <div className="max-w-[860px] mx-auto animate-fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <h2 className="font-serif text-3xl text-ink">面试结果</h2>
        <button
          onClick={() => navigate('/dashboard')}
          className="text-sm text-ink-muted hover:text-accent transition-colors duration-150"
        >
          返回仪表盘
        </button>
      </div>

      {/* Overview */}
      <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6 mb-8">
        <div className="grid grid-cols-4 gap-6 pb-6 border-b border-border-light">
          <div>
            <p className="font-medium text-ink text-lg mb-1">{result.category}</p>
            <p className="text-xs text-ink-muted">技术领域</p>
          </div>
          <div>
            <p className="font-mono text-3xl text-accent mb-1">{result.score}</p>
            <p className="text-xs text-ink-muted">总分</p>
          </div>
          <div>
            <p className="font-mono text-3xl text-success mb-1">{result.correct_count}/{result.total_questions}</p>
            <p className="text-xs text-ink-muted">正确率</p>
          </div>
          <div>
            <p className="text-sm text-ink-secondary mb-1">{result.completed_at?.slice(0, 10) || '-'}</p>
            <p className="text-xs text-ink-muted">完成日期</p>
          </div>
        </div>
      </div>

      {/* Answer details */}
      <h3 className="text-sm font-medium text-ink mb-5">答题详情</h3>
      <div className="space-y-4">
        {result.answers?.map((a: any, index: number) => (
          <div key={a.id} className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] p-6">
            {/* Question header */}
            <div className="flex items-center gap-2 mb-4">
              <span className="text-xs text-ink-muted font-mono">第 {index + 1} 题</span>
              <span className="text-xs px-2 py-0.5 bg-accent-light text-accent rounded-md">{a.question_type}</span>
              <span className={`text-xs px-2 py-0.5 rounded-md ${
                a.score >= 80 ? 'bg-success-light text-success' : 'bg-error-light text-error'
              }`}>
                {a.score >= 80 ? '正确' : '有误'} - {a.score}分
              </span>
            </div>

            {/* Question text */}
            <p className="text-ink font-medium mb-5 leading-relaxed">{a.question_text}</p>

            {/* Answer comparison */}
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <p className="text-xs text-ink-muted mb-2">你的答案</p>
                <p className="text-sm text-ink-secondary bg-surface-secondary p-3 rounded-md leading-relaxed">{a.user_answer}</p>
              </div>
              <div>
                <p className="text-xs text-ink-muted mb-2">参考答案</p>
                <p className="text-sm text-ink-secondary bg-success-light/50 p-3 rounded-md leading-relaxed">{a.correct_answer}</p>
              </div>
            </div>

            {/* Feedback details */}
            {a.feedback && (
              <div className="space-y-3 pt-4 border-t border-border-light">
                <div className="flex gap-2 text-xs">
                  <span className="bg-surface-secondary px-2.5 py-1 rounded-md font-mono">语义: {a.semantic_score}</span>
                  <span className="bg-surface-secondary px-2.5 py-1 rounded-md font-mono">相似度: {a.similarity_score}</span>
                  <span className="bg-surface-secondary px-2.5 py-1 rounded-md font-mono">关键词: {a.keyword_score}</span>
                </div>
                {a.feedback.brief_feedback && (
                  <p className="text-sm text-ink-secondary leading-relaxed">{a.feedback.brief_feedback}</p>
                )}
                {a.feedback.missing_concepts?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {a.feedback.missing_concepts.map((c: string, i: number) => (
                      <span key={i} className="text-xs px-2.5 py-1 bg-accent-light text-accent rounded-md">{c}</span>
                    ))}
                  </div>
                )}
                {a.feedback.suggestions?.length > 0 && (
                  <ul className="space-y-1.5">
                    {a.feedback.suggestions.map((s: string, i: number) => (
                      <li key={i} className="text-xs text-ink-secondary flex items-start gap-2">
                        <span className="w-1 h-1 rounded-full bg-ink-muted mt-1.5 shrink-0" />
                        {s}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: 验证结果页**

完成一场面试后查看结果页：
- 概览 4 列，分割线分隔
- 答题详情卡片，双列答案对比
- 分数构成小标签

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/InterviewResultPage.tsx
git commit -m "feat(ui): redesign interview result page with overview and answer cards"
```

---

### Task 7: 错题本重设计

**Files:**
- Modify: `frontend/src/pages/WrongQuestionsPage.tsx`

- [ ] **Step 1: 重写 WrongQuestionsPage.tsx**

将 `frontend/src/pages/WrongQuestionsPage.tsx` 完整替换为：

```tsx
import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listWrongQuestions, getWrongQuestionStats, deleteWrongQuestion } from '../api/wrongQuestions';
import { getCategories } from '../api/interview';

export default function WrongQuestionsPage() {
  const queryClient = useQueryClient();
  const [filterCategory, setFilterCategory] = useState<string>('');
  const [filterMastered, setFilterMastered] = useState<boolean | undefined>(undefined);

  const { data: categoriesData } = useQuery({ queryKey: ['categories'], queryFn: getCategories });
  const { data: statsData } = useQuery({ queryKey: ['wrong-questions-stats'], queryFn: getWrongQuestionStats });
  const { data: questionsData, isLoading } = useQuery({
    queryKey: ['wrong-questions', filterCategory, filterMastered],
    queryFn: () => listWrongQuestions({
      category: filterCategory || undefined,
      mastered: filterMastered,
    }),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteWrongQuestion,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['wrong-questions'] });
      queryClient.invalidateQueries({ queryKey: ['wrong-questions-stats'] });
    },
  });

  const stats = statsData?.data;
  const questions = questionsData?.data || [];
  const categories = categoriesData?.data?.categories || [];
  const masteryRate = stats && stats.total > 0 ? Math.round((stats.mastered / stats.total) * 100) : 0;

  return (
    <div className="max-w-4xl animate-fade-in-up">
      <h2 className="font-serif text-3xl text-ink mb-8">错题本</h2>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-4 gap-5 mb-8">
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-ink-muted mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{stats.total}</p>
            <p className="text-xs text-ink-secondary">总错题</p>
          </div>
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-warning mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{stats.pending}</p>
            <p className="text-xs text-ink-secondary">待复习</p>
          </div>
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-success mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{stats.mastered}</p>
            <p className="text-xs text-ink-secondary">已掌握</p>
          </div>
          <div className="bg-surface p-5 rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)]">
            <div className="w-2.5 h-2.5 rounded-full bg-accent mb-3" />
            <p className="font-mono text-3xl text-ink mb-1">{masteryRate}%</p>
            <p className="text-xs text-ink-secondary">掌握率</p>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="flex gap-4 mb-6">
        <select
          value={filterCategory}
          onChange={(e) => setFilterCategory(e.target.value)}
          className="px-0 py-2 bg-transparent border-0 border-b border-border text-sm text-ink focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200"
        >
          <option value="">全部领域</option>
          {categories.map((cat: string) => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>
        <select
          value={filterMastered === undefined ? '' : filterMastered ? 'true' : 'false'}
          onChange={(e) => {
            const v = e.target.value;
            setFilterMastered(v === '' ? undefined : v === 'true');
          }}
          className="px-0 py-2 bg-transparent border-0 border-b border-border text-sm text-ink focus:border-accent focus:border-b-2 focus:ring-0 focus:outline-none transition-colors duration-200"
        >
          <option value="">全部状态</option>
          <option value="false">待复习</option>
          <option value="true">已掌握</option>
        </select>
      </div>

      {/* Question list */}
      {isLoading ? (
        <p className="text-ink-muted text-sm">加载中...</p>
      ) : questions.length === 0 ? (
        <p className="text-ink-muted text-sm text-center py-12">暂无错题，继续加油</p>
      ) : (
        <div>
          {questions.map((q: any) => (
            <div
              key={q.id}
              className="flex items-start justify-between py-4 border-b border-border-light hover:bg-surface-secondary -mx-2 px-2 rounded transition-colors duration-150"
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-xs px-2 py-0.5 bg-accent-light text-accent rounded-md">{q.category}</span>
                  <span className="text-xs px-2 py-0.5 bg-surface-tertiary text-ink-muted rounded-md">{q.question_type}</span>
                  {q.mastered && <span className="text-xs px-2 py-0.5 bg-success-light text-success rounded-md">已掌握</span>}
                </div>
                <p className="text-sm text-ink leading-relaxed">{q.question_text}</p>
                <p className="text-xs text-ink-muted mt-2 font-mono">
                  复习 {q.review_count} 次 · 连续正确 {q.consecutive_correct} 次
                </p>
              </div>
              <button
                onClick={() => deleteMutation.mutate(q.id)}
                className="text-ink-muted hover:text-error text-xs ml-4 shrink-0 transition-colors duration-150"
              >
                删除
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 2: 验证错题本**

检查统计卡片、底线式筛选器、列表行间细线分隔、hover 底色

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/WrongQuestionsPage.tsx
git commit -m "feat(ui): redesign wrong questions page with stat cards and list layout"
```

---

### Task 8: 错题复习页重设计

**Files:**
- Modify: `frontend/src/pages/ReviewPage.tsx`

- [ ] **Step 1: 重写 ReviewPage.tsx**

将 `frontend/src/pages/ReviewPage.tsx` 完整替换为：

```tsx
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
```

- [ ] **Step 2: 验证复习页**

检查选择阶段底线式下拉框、答题阶段琥珀色标签、反馈阶段掌握提示

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/ReviewPage.tsx
git commit -m "feat(ui): redesign review page with amber labels and mastery indicators"
```

---

### Task 9: 学习进度页重设计

**Files:**
- Modify: `frontend/src/pages/ProgressPage.tsx`

- [ ] **Step 1: 重写 ProgressPage.tsx**

将 `frontend/src/pages/ProgressPage.tsx` 完整替换为：

```tsx
import { useQuery } from '@tanstack/react-query';
import { getAllProgress } from '../api/progress';

export default function ProgressPage() {
  const { data: progressData, isLoading } = useQuery({
    queryKey: ['all-progress'],
    queryFn: getAllProgress,
  });

  if (isLoading) return <p className="text-ink-muted text-sm">加载中...</p>;

  const progress = progressData?.data || [];

  return (
    <div className="max-w-4xl animate-fade-in-up">
      <h2 className="font-serif text-3xl text-ink mb-8">学习进度</h2>

      {progress.length === 0 ? (
        <p className="text-ink-muted text-sm text-center py-12">暂无学习数据</p>
      ) : (
        <div className="bg-surface rounded-xl shadow-[0_1px_3px_rgba(0,0,0,0.04)] overflow-hidden">
          {/* Table header */}
          <div className="grid grid-cols-6 gap-4 px-6 py-3 border-b border-border">
            <span className="text-xs text-ink-muted font-medium">技术领域</span>
            <span className="text-xs text-ink-muted font-medium text-center">答题数</span>
            <span className="text-xs text-ink-muted font-medium text-center">正确数</span>
            <span className="text-xs text-ink-muted font-medium text-center">准确率</span>
            <span className="text-xs text-ink-muted font-medium text-center">待复习</span>
            <span className="text-xs text-ink-muted font-medium text-center">已掌握</span>
          </div>

          {/* Table rows */}
          {progress.map((cat: any) => {
            const accuracyPercent = cat.total_answered > 0 ? Math.round(cat.accuracy_rate * 100) : 0;
            const accuracyClass = cat.accuracy_rate >= 80
              ? 'bg-accent-light text-accent'
              : cat.accuracy_rate >= 50
                ? 'bg-warning-light text-warning'
                : cat.total_answered > 0
                  ? 'bg-error-light text-error'
                  : 'bg-surface-tertiary text-ink-muted';

            return (
              <div
                key={cat.category}
                className="grid grid-cols-6 gap-4 px-6 py-4 border-b border-border-light last:border-0 hover:bg-surface-secondary transition-colors duration-150"
              >
                <span className="text-sm font-medium text-ink">{cat.category}</span>
                <span className="text-sm font-mono text-ink-secondary text-center">{cat.total_answered}</span>
                <span className="text-sm font-mono text-ink-secondary text-center">{cat.total_correct}</span>
                <span className="text-center">
                  <span className={`text-xs px-2 py-0.5 rounded-md font-mono font-medium ${accuracyClass}`}>
                    {cat.total_answered > 0 ? `${accuracyPercent}%` : '-'}
                  </span>
                </span>
                <span className="text-center">
                  {cat.wrong_count > 0 ? (
                    <span className="text-sm text-warning font-medium font-mono">{cat.wrong_count}</span>
                  ) : (
                    <span className="text-sm text-ink-muted font-mono">0</span>
                  )}
                </span>
                <span className="text-center">
                  {cat.mastered_count > 0 ? (
                    <span className="text-sm text-success font-medium font-mono">{cat.mastered_count}</span>
                  ) : (
                    <span className="text-sm text-ink-muted font-mono">0</span>
                  )}
                </span>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 2: 验证进度页**

检查极简列表式表格、表头分割线、行间细线、hover 底色、准确率标签颜色

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/ProgressPage.tsx
git commit -m "feat(ui): redesign progress page with minimal list-style table"
```

---

### Task 10: 全局验证与最终调整

**Files:**
- Potentially modify: any file from Tasks 1-9 if issues found

- [ ] **Step 1: 启动 dev server 并全流程测试**

Run: `cd frontend && npm run dev`

在浏览器中完整走一遍所有流程：
1. 访问 `/login` — 检查双栏布局、底线输入框、字体加载
2. 登录后 `/dashboard` — 检查统计卡、进度条、最近面试列表
3. `/interview` — 选择领域 → 答题 → 提交 → 反馈 → 下一题 → 完成
4. `/interview/:id/result` — 检查结果概览、答题详情
5. `/wrong-questions` — 检查统计、筛选、列表
6. `/review` — 开始复习 → 答题 → 反馈
7. `/progress` — 检查表格

- [ ] **Step 2: 检查 Tailwind v4 自定义主题变量是否生效**

在 DevTools 中检查：
- `font-serif` 是否渲染为 Instrument Serif
- `font-mono` 是否渲染为 JetBrains Mono
- `text-accent` 是否为 `#4F46E5`
- `bg-accent-light` 是否为 `#EEF2FF`

如果变量未生效，检查 `index.css` 中 `@theme` 块的语法是否与 Tailwind v4 兼容。

- [ ] **Step 3: 修复发现的问题**

根据 Step 1-2 的测试结果，修复任何样式或功能问题。

- [ ] **Step 4: 最终 commit**

```bash
git add -A
git commit -m "feat(ui): complete MoBai theme redesign for all pages"
```
