import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { 
  MessageSquare, Globe, Image as ImageIcon, Newspaper, 
  ShieldCheck, AlertTriangle, ArrowRight, Upload, 
  Sparkles, CheckCircle2, PhoneCall, Zap, Lock 
} from 'lucide-react';
import { scannerService } from '../services/api';
import RiskReport from '../components/RiskReport';

export default function Home({ t, lang, user }) {
  const [activeTab, setActiveTab] = useState('message'); // 'message', 'url', 'screenshot', 'news'
  
  // Inputs
  const [messageInput, setMessageInput] = useState('');
  const [urlInput, setUrlInput] = useState('');
  const [screenshotFile, setScreenshotFile] = useState(null);
  const [screenshotPreview, setScreenshotPreview] = useState(null);
  const [newsInput, setNewsInput] = useState('');

  // Execution states
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [scanResult, setScanResult] = useState(null);
  const [submittedSnippet, setSubmittedSnippet] = useState('');

  // Example Prompts for One-Click Testing
  const quickExamples = {
    message: [
      {
        label: "Electricity Cut SMS",
        text: "Dear Consumer, Your electricity will be disconnected tonight at 9:30 PM from the power office because your previous bill was not updated. Immediately contact electricity officer Mr. Sharma on 9876543210."
      },
      {
        label: "Digital Arrest Call",
        text: "Urgent Notice from CBI Cyber Crime Cell Mumbai: An arrest warrant has been issued against your Aadhaar card for money laundering parcel seized by Customs. Stay on Skype video call for Digital Arrest verification."
      },
      {
        label: "YouTube Like Job",
        text: "Part time work from home opportunity! Earn Rs 5,000 daily just by liking YouTube videos and rating Google Maps. Join VIP Telegram group to claim Rs 500 bonus immediately."
      }
    ],
    url: [
      { label: "Phishing SBI Link", text: "http://onlinesbi-kyc-verification.serveo.net/login.php" },
      { label: "Fake Free Recharge", text: "http://pm-modi-free-5g-recharge.xyz/claim?id=9928" },
      { label: "Legitimate Bank", text: "https://www.onlinesbi.sbi" }
    ],
    news: [
      { label: "UNESCO Anthem", text: "UNESCO has declared the Indian National Anthem as the best national anthem in the world. Forward to all groups." },
      { label: "500 Note Ban", text: "RBI circular: Any 500 rupee note having a star (*) symbol in serial number has been banned and will not be accepted by banks." },
      { label: "Free Laptop Yojana", text: "Central Government offering free laptops to all students who click on this link and register before Sunday." }
    ]
  };

  const handleScreenshotChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        setError('Image file exceeds the 5MB size limit.');
        return;
      }
      setScreenshotFile(file);
      setScreenshotPreview(URL.createObjectURL(file));
      setError('');
    }
  };

  const handleScan = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setScanResult(null);

    try {
      let res;
      if (activeTab === 'message') {
        if (!messageInput.trim()) {
          setError('Please enter message text to scan.');
          setLoading(false);
          return;
        }
        setSubmittedSnippet(messageInput);
        res = await scannerService.analyzeMessage(messageInput, lang);
      } else if (activeTab === 'url') {
        if (!urlInput.trim()) {
          setError('Please enter a website link or URL to inspect.');
          setLoading(false);
          return;
        }
        setSubmittedSnippet(urlInput);
        res = await scannerService.analyzeUrl(urlInput);
      } else if (activeTab === 'screenshot') {
        if (!screenshotFile) {
          setError('Please select or drag an image screenshot to upload.');
          setLoading(false);
          return;
        }
        setSubmittedSnippet(`[Screenshot OCR]: ${screenshotFile.name}`);
        const formData = new FormData();
        formData.append('file', screenshotFile);
        res = await scannerService.analyzeScreenshot(formData);
      } else if (activeTab === 'news') {
        if (!newsInput.trim()) {
          setError('Please enter a claim or viral forward to verify.');
          setLoading(false);
          return;
        }
        setSubmittedSnippet(newsInput);
        res = await scannerService.verifyNews(newsInput);
      }

      setScanResult(res.data);
    } catch (err) {
      console.error('Scan error', err);
      const msg = err.response?.data?.detail || 'An error occurred during threat inspection. Please try again.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      
      {/* Hero Section */}
      <div className="text-center max-w-3xl mx-auto space-y-4 pt-4 pb-10">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-semibold tracking-wide shadow-sm">
          <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
          <span>{t.hero.badge}</span>
        </div>

        <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white leading-tight">
          {t.hero.titleStart}{' '}
          <span className="bg-gradient-to-r from-blue-400 via-cyan-400 to-indigo-300 bg-clip-text text-transparent">
            {t.hero.titleGradient}
          </span>{' '}
          {t.hero.titleEnd}
        </h1>

        <p className="text-slate-300 text-base sm:text-lg leading-relaxed max-w-2xl mx-auto">
          {t.hero.subtitle}
        </p>

        {/* Quick Helpline Indicator */}
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900/80 border border-slate-800 text-xs text-slate-300">
          <PhoneCall className="w-3.5 h-3.5 text-emerald-400" />
          <span>Financial Fraud Golden Hour? Dial <strong className="text-emerald-400">1930</strong> immediately</span>
        </div>
      </div>

      {/* Multi-Tab Instant Scanner Card */}
      <div className="max-w-4xl mx-auto bg-[#0d1635] border border-slate-800 rounded-3xl shadow-2xl shadow-blue-950/30 overflow-hidden">
        
        {/* Navigation Tabs */}
        <div className="grid grid-cols-2 sm:grid-cols-4 border-b border-slate-800 bg-[#090d1a]">
          <button
            onClick={() => { setActiveTab('message'); setScanResult(null); setError(''); }}
            className={`py-4 px-3 flex items-center justify-center gap-2 text-xs sm:text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'message'
                ? 'border-blue-500 text-blue-400 bg-blue-500/5'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <MessageSquare className="w-4 h-4" />
            <span>{t.scanners.tabMessage}</span>
          </button>

          <button
            onClick={() => { setActiveTab('url'); setScanResult(null); setError(''); }}
            className={`py-4 px-3 flex items-center justify-center gap-2 text-xs sm:text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'url'
                ? 'border-blue-500 text-blue-400 bg-blue-500/5'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Globe className="w-4 h-4" />
            <span>{t.scanners.tabUrl}</span>
          </button>

          <button
            onClick={() => { setActiveTab('screenshot'); setScanResult(null); setError(''); }}
            className={`py-4 px-3 flex items-center justify-center gap-2 text-xs sm:text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'screenshot'
                ? 'border-blue-500 text-blue-400 bg-blue-500/5'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <ImageIcon className="w-4 h-4" />
            <span>{t.scanners.tabScreenshot}</span>
          </button>

          <button
            onClick={() => { setActiveTab('news'); setScanResult(null); setError(''); }}
            className={`py-4 px-3 flex items-center justify-center gap-2 text-xs sm:text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'news'
                ? 'border-blue-500 text-blue-400 bg-blue-500/5'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Newspaper className="w-4 h-4" />
            <span>{t.scanners.tabNews}</span>
          </button>
        </div>

        {/* Scanner Form Body */}
        <div className="p-6 sm:p-8">
          <form onSubmit={handleScan} className="space-y-4">
            
            {/* Tab 1: Message Scanner */}
            {activeTab === 'message' && (
              <div className="space-y-3">
                <textarea
                  rows={4}
                  value={messageInput}
                  onChange={(e) => setMessageInput(e.target.value)}
                  placeholder={t.scanners.msgPlaceholder}
                  className="w-full bg-[#0a0e1a] border border-slate-700/80 rounded-2xl p-4 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors resize-none"
                />

                {/* Example Chips */}
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <span className="text-xs text-slate-400">Quick Test Samples:</span>
                  {quickExamples.message.map((ex, idx) => (
                    <button
                      type="button"
                      key={idx}
                      onClick={() => setMessageInput(ex.text)}
                      className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-medium transition-colors"
                    >
                      {ex.label}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Tab 2: URL / Phishing Scanner */}
            {activeTab === 'url' && (
              <div className="space-y-3">
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                    <Globe className="w-5 h-5 text-slate-500" />
                  </div>
                  <input
                    type="text"
                    value={urlInput}
                    onChange={(e) => setUrlInput(e.target.value)}
                    placeholder={t.scanners.urlPlaceholder}
                    className="w-full bg-[#0a0e1a] border border-slate-700/80 rounded-2xl pl-12 pr-4 py-3.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                  />
                </div>

                {/* Example Chips */}
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <span className="text-xs text-slate-400">Quick Test Samples:</span>
                  {quickExamples.url.map((ex, idx) => (
                    <button
                      type="button"
                      key={idx}
                      onClick={() => setUrlInput(ex.text)}
                      className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-medium transition-colors"
                    >
                      {ex.label}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Tab 3: Screenshot OCR Scanner */}
            {activeTab === 'screenshot' && (
              <div className="space-y-4">
                <label className="border-2 border-dashed border-slate-700 hover:border-blue-500 rounded-2xl p-6 flex flex-col items-center justify-center cursor-pointer transition-colors bg-[#0a0e1a]/60">
                  <Upload className="w-8 h-8 text-blue-400 mb-2" />
                  <span className="text-sm font-semibold text-slate-200">
                    {t.scanners.screenshotTitle}
                  </span>
                  <span className="text-xs text-slate-500 mt-1">
                    {t.scanners.screenshotDesc}
                  </span>
                  <input
                    type="file"
                    accept="image/png, image/jpeg, image/webp"
                    onChange={handleScreenshotChange}
                    className="hidden"
                  />
                </label>

                {screenshotPreview && (
                  <div className="flex items-center gap-4 p-3 bg-slate-900 rounded-xl border border-slate-800">
                    <img 
                      src={screenshotPreview} 
                      alt="Upload Preview" 
                      className="w-16 h-16 object-cover rounded-lg border border-slate-700" 
                    />
                    <div className="text-xs text-slate-300 truncate flex-1">
                      <p className="font-semibold text-white">{screenshotFile.name}</p>
                      <p className="text-slate-500">{(screenshotFile.size / 1024).toFixed(1)} KB</p>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Tab 4: Fake News / Viral Hoax Checker */}
            {activeTab === 'news' && (
              <div className="space-y-3">
                <textarea
                  rows={3}
                  value={newsInput}
                  onChange={(e) => setNewsInput(e.target.value)}
                  placeholder={t.scanners.newsPlaceholder}
                  className="w-full bg-[#0a0e1a] border border-slate-700/80 rounded-2xl p-4 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors resize-none"
                />

                {/* Example Chips */}
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <span className="text-xs text-slate-400">Quick Test Samples:</span>
                  {quickExamples.news.map((ex, idx) => (
                    <button
                      type="button"
                      key={idx}
                      onClick={() => setNewsInput(ex.text)}
                      className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-medium transition-colors"
                    >
                      {ex.label}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {error && (
              <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
                {error}
              </div>
            )}

            {/* Submit Action Button */}
            <div className="pt-2">
              <button
                type="submit"
                disabled={loading}
                className="w-full py-3.5 px-6 rounded-2xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-xl shadow-blue-600/25 transition-all disabled:opacity-50"
              >
                {loading ? (
                  <>
                    <Zap className="w-4 h-4 animate-spin text-cyan-300" />
                    <span>{t.scanners.analyzing}</span>
                  </>
                ) : (
                  <>
                    <span>
                      {activeTab === 'message' && t.scanners.msgBtn}
                      {activeTab === 'url' && t.scanners.urlBtn}
                      {activeTab === 'screenshot' && t.scanners.screenshotBtn}
                      {activeTab === 'news' && t.scanners.newsBtn}
                    </span>
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>
            </div>

          </form>

          {/* Result Output Display */}
          {scanResult && (
            <RiskReport
              result={scanResult}
              scanType={activeTab}
              submittedContent={submittedSnippet}
              t={t}
              lang={lang}
            />
          )}

        </div>

      </div>

      {/* Cyber Defense Highlights / Advisory Cards */}
      <div className="mt-20 max-w-6xl mx-auto">
        <div className="text-center mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">
            Top Emerging Digital Fraud Vectors in India
          </h2>
          <p className="text-slate-400 text-xs sm:text-sm mt-1">
            Understanding attack signatures is the strongest defense.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          
          <div className="p-6 rounded-2xl bg-[#0d1635] border border-slate-800 space-y-3 hover:border-slate-700 transition-colors">
            <div className="w-10 h-10 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center justify-center text-rose-400 font-bold">
              🚨
            </div>
            <h3 className="text-base font-bold text-white">Digital Arrest Extortion</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Fraudsters impersonate CBI, Police, or Customs via Skype video calls, threatening immediate arrest unless money is wired to 'government reserve accounts'.
            </p>
            <Link to="/alerts" className="text-xs text-blue-400 font-semibold inline-flex items-center gap-1 hover:underline pt-2">
              Learn Defense Protocol →
            </Link>
          </div>

          <div className="p-6 rounded-2xl bg-[#0d1635] border border-slate-800 space-y-3 hover:border-slate-700 transition-colors">
            <div className="w-10 h-10 rounded-xl bg-amber-500/10 border border-amber-500/30 flex items-center justify-center text-amber-400 font-bold">
              📱
            </div>
            <h3 className="text-base font-bold text-white">UPI QR Code Scam</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Online marketplace buyers send QR codes claiming: "Scan this to receive payment." Remember: Entering your UPI PIN ALWAYS debits money!
            </p>
            <Link to="/alerts" className="text-xs text-blue-400 font-semibold inline-flex items-center gap-1 hover:underline pt-2">
              Learn Defense Protocol →
            </Link>
          </div>

          <div className="p-6 rounded-2xl bg-[#0d1635] border border-slate-800 space-y-3 hover:border-slate-700 transition-colors">
            <div className="w-10 h-10 rounded-xl bg-blue-500/10 border border-blue-500/30 flex items-center justify-center text-blue-400 font-bold">
              ⚡
            </div>
            <h3 className="text-base font-bold text-white">Electricity Bill Smishing</h3>
            <p className="text-xs text-slate-300 leading-relaxed">
              Urgent SMS threats claiming power will be cut tonight at 9:30 PM. Attackers trick victims into calling fake numbers or installing AnyDesk.
            </p>
            <Link to="/alerts" className="text-xs text-blue-400 font-semibold inline-flex items-center gap-1 hover:underline pt-2">
              Learn Defense Protocol →
            </Link>
          </div>

        </div>
      </div>

    </div>
  );
}

