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
