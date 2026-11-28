import React, { useState, useEffect } from 'react';
import { Routes, Route } from 'react-router-dom';

// Components
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import ChatbotWidget from './components/ChatbotWidget';

// Pages
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import ForgotPassword from './pages/ForgotPassword';
import ScanHistory from './pages/ScanHistory';
import QuizCenter from './pages/QuizCenter';
import ReportScam from './pages/ReportScam';
import MyReports from './pages/MyReports';
import ScamAlerts from './pages/ScamAlerts';
import AlertDetail from './pages/AlertDetail';
import AdminDashboard from './pages/AdminDashboard';

// Translations
import en from './translations/en';
import hi from './translations/hi';

const translations = { en, hi };

export default function App() {
  const [lang, setLang] = useState(() => localStorage.getItem('trustshield_lang') || 'en');
  const [user, setUser] = useState(() => {
    try {
      const stored = localStorage.getItem('trustshield_user');
      return stored ? JSON.parse(stored) : null;
    } catch {
      return null;
    }
  });

  const t = translations[lang] || translations.en;

  // Persist language preference
  useEffect(() => {
    localStorage.setItem('trustshield_lang', lang);
  }, [lang]);

  // Listen for auth_state_changed events (e.g. token expired in interceptor)
  useEffect(() => {
    const handleAuthChange = () => {
      const stored = localStorage.getItem('trustshield_user');
      setUser(stored ? JSON.parse(stored) : null);
    };
    window.addEventListener('auth_state_changed', handleAuthChange);
    return () => window.removeEventListener('auth_state_changed', handleAuthChange);
  }, []);

  const handleLoginSuccess = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('trustshield_token');
    localStorage.removeItem('trustshield_user');
    setUser(null);
    window.dispatchEvent(new Event('auth_state_changed'));
  };

  return (
    <div className="min-h-screen flex flex-col bg-[#0a0e1a]">
      <Navbar
        lang={lang}
        setLang={setLang}
        t={t}
        user={user}
        onLogout={handleLogout}
      />

      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Home t={t} lang={lang} user={user} />} />
          <Route path="/login" element={<Login onLoginSuccess={handleLoginSuccess} t={t} lang={lang} />} />
          <Route path="/register" element={<Register onLoginSuccess={handleLoginSuccess} t={t} lang={lang} />} />
          <Route path="/forgot-password" element={<ForgotPassword t={t} lang={lang} />} />
          <Route path="/reset-password" element={<ForgotPassword t={t} lang={lang} />} />
          <Route path="/history" element={<ScanHistory user={user} t={t} lang={lang} />} />
          <Route path="/quiz" element={<QuizCenter t={t} lang={lang} />} />
          <Route path="/report-scam" element={<ReportScam user={user} t={t} lang={lang} />} />
          <Route path="/my-reports" element={<MyReports user={user} t={t} lang={lang} />} />
          <Route path="/alerts" element={<ScamAlerts t={t} lang={lang} />} />
          <Route path="/alerts/:id" element={<AlertDetail t={t} lang={lang} />} />
          <Route path="/admin" element={<AdminDashboard user={user} t={t} lang={lang} />} />
        </Routes>
      </main>

      <Footer t={t} lang={lang} />
      <ChatbotWidget lang={lang} />
    </div>
  );
}

