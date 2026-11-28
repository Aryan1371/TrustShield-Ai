import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { 
  FileWarning, Upload, Send, CheckCircle2, PhoneCall, 
  AlertTriangle, Calendar, Phone, Globe, MessageSquare, FileText 
} from 'lucide-react';
import { communityService } from '../services/api';

const SCAM_CATEGORIES = [
  'Digital Arrest / Impersonation',
  'UPI / QR Code Payment Fraud',
  'SMS Phishing (Smishing)',
  'Malicious APK / Malware',
  'Job / Task / Ponzi Scam',
  'Fake Customer Care',
  'Electricity Bill Scam',
  'Romance / Pig Butchering Scam',
  'Lottery / Prize Scam',
  'Fake Banking KYC / OTP Theft',
  'Crypto / Investment Fraud',
  'Other'
];

export default function ReportScam({ user, t, lang }) {
  const navigate = useNavigate();
  const [category, setCategory] = useState('');
  const [description, setDescription] = useState('');
  const [suspiciousUrl, setSuspiciousUrl] = useState('');
  const [phoneNumber, setPhoneNumber] = useState('');
  const [message, setMessage] = useState('');
  const [incidentDate, setIncidentDate] = useState('');
  const [screenshot, setScreenshot] = useState(null);
  const [screenshotPreview, setScreenshotPreview] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(null); // { reference_id: ... }

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        setError('Screenshot exceeds the 5MB size limit.');
        return;
      }
      setScreenshot(file);
      setScreenshotPreview(URL.createObjectURL(file));
      setError('');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!category) {
      setError('Please select a scam category.');
      return;
    }
    if (!description.trim() || description.trim().length < 20) {
      setError('Please provide a detailed description of the incident (at least 20 characters).');
      return;
    }

    setLoading(true);

    try {
      const formData = new FormData();
      formData.append('category', category);
      formData.append('description', description.trim());
      if (suspiciousUrl.trim()) formData.append('suspicious_url', suspiciousUrl.trim());
      if (phoneNumber.trim()) formData.append('phone_number', phoneNumber.trim());
      if (message.trim()) formData.append('message', message.trim());
      if (incidentDate) formData.append('incident_date', incidentDate);
      if (screenshot) formData.append('screenshot', screenshot);

      const res = await communityService.createReport(formData);
      setSuccess(res.data);
    } catch (err) {
      console.error('Report submission error', err);
      const msg = err.response?.data?.detail || 'Failed to submit report. Please try again.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  // Success state
  if (success) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-6">
        <div className="w-20 h-20 rounded-full bg-emerald-500/20 border-2 border-emerald-500/40 flex items-center justify-center mx-auto text-emerald-400">
          <CheckCircle2 className="w-10 h-10" />
        </div>
        <h2 className="text-2xl font-bold text-white">{t.community.successTitle}</h2>
        <div className="inline-block px-6 py-3 rounded-2xl bg-[#0d1635] border border-slate-800 text-center">
          <div className="text-xs text-slate-400 mb-1">{t.community.refId}</div>
          <div className="text-xl font-mono font-bold text-cyan-400 tracking-widest">{success.reference_id}</div>
        </div>
        <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-200 text-xs max-w-md mx-auto">
          <AlertTriangle className="w-4 h-4 text-amber-400 inline mr-1.5" />
          {t.community.notice}
        </div>
        <div className="flex items-center justify-center gap-3 pt-4">
          <Link
            to="/my-reports"
            className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold"
          >
            View My Reports
          </Link>
          <a
            href="tel:1930"
            className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold flex items-center gap-1.5"
          >
            <PhoneCall className="w-3.5 h-3.5" />
            Dial 1930
          </a>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

      {/* Header */}
      <div className="text-center space-y-3 mb-10">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs font-semibold">
          <FileWarning className="w-3.5 h-3.5" />
          <span>Citizen Threat Intelligence</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-white">
          {t.community.title}
        </h1>
        <p className="text-sm text-slate-400 max-w-xl mx-auto">
          {t.community.subtitle}
        </p>
      </div>

      {/* Report Form */}
      <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-6 sm:p-8 shadow-2xl">
        
        {error && (
          <div className="mb-6 p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
            {error}
          </div>
        )}

        {!user && (
          <div className="mb-6 p-3.5 rounded-xl bg-blue-500/10 border border-blue-500/30 text-blue-300 text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 flex-shrink-0" />
            <span>
              You are submitting anonymously.{' '}
              <Link to="/login" className="text-blue-400 underline font-semibold">Log in</Link>{' '}
              to track your report status.
            </span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-5">

          {/* Category Selector */}
          <div>
            <label className="flex items-center gap-1.5 text-xs font-bold text-slate-300 mb-2">
              <FileText className="w-3.5 h-3.5 text-blue-400" />
              {t.community.category} *
            </label>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              required
              className="w-full bg-[#0a0e1a] border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500 transition-colors"
            >
              <option value="">-- Select scam category --</option>
              {SCAM_CATEGORIES.map(cat => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
          </div>

          {/* Incident Date */}
          <div>
            <label className="flex items-center gap-1.5 text-xs font-bold text-slate-300 mb-2">
              <Calendar className="w-3.5 h-3.5 text-blue-400" />
              {t.community.incidentDate}
            </label>
            <input
              type="date"
              value={incidentDate}
              onChange={(e) => setIncidentDate(e.target.value)}
              className="w-full bg-[#0a0e1a] border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500 transition-colors"
            />
          </div>

          {/* Two-Column: Phone & URL */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="flex items-center gap-1.5 text-xs font-bold text-slate-300 mb-2">
                <Phone className="w-3.5 h-3.5 text-blue-400" />
                {t.community.phone}
              </label>
              <input
                type="text"
                value={phoneNumber}
                onChange={(e) => setPhoneNumber(e.target.value)}
                placeholder="+91 98765 43210"
                className="w-full bg-[#0a0e1a] border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
              />
            </div>
            <div>
              <label className="flex items-center gap-1.5 text-xs font-bold text-slate-300 mb-2">
                <Globe className="w-3.5 h-3.5 text-blue-400" />
                {t.community.url}
              </label>
              <input
                type="text"
                value={suspiciousUrl}
                onChange={(e) => setSuspiciousUrl(e.target.value)}
                placeholder="https://suspicious-site.xyz/login"
                className="w-full bg-[#0a0e1a] border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
              />
            </div>
          </div>

          {/* Message Text */}
          <div>
            <label className="flex items-center gap-1.5 text-xs font-bold text-slate-300 mb-2">
              <MessageSquare className="w-3.5 h-3.5 text-blue-400" />
              {t.community.message}
            </label>
            <textarea
              rows={3}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Paste the scam message, SMS text, or WhatsApp conversation here..."
              className="w-full bg-[#0a0e1a] border border-slate-700 rounded-xl p-4 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors resize-none"
            />
          </div>

          {/* Description */}
          <div>
            <label className="flex items-center gap-1.5 text-xs font-bold text-slate-300 mb-2">
              <FileWarning className="w-3.5 h-3.5 text-blue-400" />
              {t.community.description} *
            </label>
            <textarea
              rows={4}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
              minLength={20}
              placeholder="Describe the incident in detail: What happened? How did the scammer contact you? Were any payments made?..."
              className="w-full bg-[#0a0e1a] border border-slate-700 rounded-xl p-4 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors resize-none"
            />
          </div>

          {/* Screenshot Upload */}
          <div>
            <label className="flex items-center gap-1.5 text-xs font-bold text-slate-300 mb-2">
              <Upload className="w-3.5 h-3.5 text-blue-400" />
              {t.community.screenshot}
            </label>
            <label className="border-2 border-dashed border-slate-700 hover:border-blue-500 rounded-2xl p-4 flex items-center justify-center gap-3 cursor-pointer transition-colors bg-[#0a0e1a]/60">
              <Upload className="w-5 h-5 text-slate-500" />
              <span className="text-xs text-slate-400">
                {screenshot ? screenshot.name : 'Click to select screenshot evidence (PNG, JPEG, WEBP, max 5MB)'}
              </span>
              <input
                type="file"
                accept="image/png, image/jpeg, image/webp"
                onChange={handleFileChange}
                className="hidden"
              />
            </label>
            {screenshotPreview && (
              <img src={screenshotPreview} alt="Preview" className="mt-2 h-20 rounded-lg border border-slate-700" />
            )}
          </div>

          {/* Submit Button */}
          <div className="pt-4">
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3.5 rounded-2xl bg-gradient-to-r from-rose-600 to-pink-600 hover:from-rose-500 hover:to-pink-500 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-xl shadow-rose-600/25 transition-all disabled:opacity-50"
            >
              <Send className="w-4 h-4" />
              <span>{loading ? t.community.submitting : t.community.submitBtn}</span>
            </button>
          </div>

        </form>
      </div>

    </div>
  );
}

