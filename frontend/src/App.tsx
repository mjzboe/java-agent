import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';
import LoginPage from './pages/LoginPage';

const queryClient = new QueryClient();

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<div>Dashboard - 待实现</div>} />
            <Route path="/interview" element={<div>Interview - 待实现</div>} />
            <Route path="/interview/:id/result" element={<div>Result - 待实现</div>} />
            <Route path="/wrong-questions" element={<div>Wrong Questions - 待实现</div>} />
            <Route path="/review" element={<div>Review - 待实现</div>} />
            <Route path="/progress" element={<div>Progress - 待实现</div>} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
