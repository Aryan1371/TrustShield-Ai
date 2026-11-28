import React from 'react';
import { Link } from 'react-router-dom';
import { Shield, PhoneCall, ExternalLink, Lock, AlertOctagon } from 'lucide-react';

export default function Footer({ t, lang }) {
  return (
    <footer className="bg-[#070b14] border-t border-slate-800/80 mt-20 text-slate-400">
      {/* 1930 Cyber Helpline Hero Banner */}
      <div className="bg-gradient-to-r from-blue-950/60 via-slate-900 to-emerald-950/60 border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-4 text-center md:text-left">
              <div className="w-12 h-12 rounded-2xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 flex-shrink-0 animate-pulse">
                <PhoneCall className="w-6 h-6" />
              </div>
              <div>
                <div className="text-white font-bold text-lg flex items-center justify-center md:justify-start gap-2">
                  <span>{t.helplineBanner.title}</span>
                  <span className="px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 text-xs font-mono font-bold border border-emerald-500/30">
                    24x7 TOLL-FREE
                  </span>
                </div>
                <p className="text-xs text-slate-300 mt-0.5">
                  {t.helplineBanner.description}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <a
                href="tel:1930"
                className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold text-sm flex items-center gap-2 shadow-lg shadow-emerald-900/30 transition-all hover:scale-[1.02]"
              >
                <PhoneCall className="w-4 h-4" />
                {t.helplineBanner.dial}
              </a>
              <a
                href="https://cybercrime.gov.in"
                target="_blank"
                rel="noreferrer"
                className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center gap-1.5 border border-slate-700 transition-colors"
              >
                <span>{t.helplineBanner.portalBtn}</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
          </div>
        </div>
      </div>

      {/* Main Footer Links */}
      <div className="max-w-7xl mx-auto px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          
          {/* Brand Info */}
          <div className="md:col-span-2 space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white font-bold">
                <Shield className="w-5 h-5" />
              </div>
              <span className="text-white font-bold text-lg tracking-tight">TrustShield AI</span>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed max-w-md">
              TrustShield AI empowers everyday Indian citizens, elderly users, and digital shoppers to identify scams, verify phishing portals, inspect APK threats, and combat viral misinformation with explainable AI risk indicators.
            </p>
            <div className="flex items-center gap-2 pt-2 text-[11px] text-slate-500">
              <Lock className="w-3.5 h-3.5 text-blue-400" />
              <span>Zero-Storage Architecture for Personal Credentials & Netbanking Data</span>
            </div>
          </div>

          {/* Scanners & Quick Links */}
          <div>
            <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider mb-3">
              Tools & Protection
            </h4>
            <ul className="space-y-2 text-xs">
              <li>
                <Link to="/" className="hover:text-blue-400 transition-colors">
                  SMS & WhatsApp Scanner
                </Link>
              </li>
              <li>
                <Link to="/" className="hover:text-blue-400 transition-colors">
                  Phishing Link & Domain Check
                </Link>
              </li>
              <li>
                <Link to="/" className="hover:text-blue-400 transition-colors">
                  Payment Receipt OCR Scanner
                </Link>
              </li>
              <li>
                <Link to="/" className="hover:text-blue-400 transition-colors">
                  Viral WhatsApp Hoax Fact-Check
                </Link>
              </li>
              <li>
                <Link to="/quiz" className="hover:text-blue-400 transition-colors">
                  Scam Awareness Quiz
                </Link>
              </li>
            </ul>
          </div>

          {/* Citizen Reporting & Advisories */}
          <div>
            <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider mb-3">
              Emergency & Reports
            </h4>
            <ul className="space-y-2 text-xs">
              <li>
                <Link to="/alerts" className="hover:text-blue-400 transition-colors">
                  Verified Scam Advisories
                </Link>
              </li>
              <li>
                <Link to="/report-scam" className="hover:text-blue-400 transition-colors">
                  File Citizen Incident Report
                </Link>
              </li>
              <li>
                <a 
                  href="https://sancharsaathi.gov.in" 
                  target="_blank" 
                  rel="noreferrer" 
                  className="hover:text-blue-400 transition-colors flex items-center gap-1"
                >
                  <span>Sanchar Saathi (Chakshu Portal)</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </li>
              <li>
                <a 
                  href="https://www.cert-in.org.in" 
                  target="_blank" 
                  rel="noreferrer" 
                  className="hover:text-blue-400 transition-colors flex items-center gap-1"
                >
                  <span>CERT-In Advisories</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </li>
              <li>
                <Link to="/admin" className="hover:text-cyan-400 transition-colors text-slate-500">
                  Moderator Access
                </Link>
              </li>
            </ul>
          </div>

        </div>

        {/* Disclaimer Bar */}
        <div className="mt-12 pt-6 border-t border-slate-800/80 flex flex-col md:flex-row items-center justify-between text-[11px] text-slate-500 gap-4">
          <p>
            © {new Date().getFullYear()} TrustShield AI. Built for the safety of digital citizens.
          </p>
          <div className="flex items-center gap-2 text-slate-400">
            <AlertOctagon className="w-3.5 h-3.5 text-amber-500 flex-shrink-0" />
            <span>Probabilistic threat detection. For formal FIR and legal action, visit cybercrime.gov.in.</span>
          </div>
        </div>
      </div>
    </footer>
  );
}

