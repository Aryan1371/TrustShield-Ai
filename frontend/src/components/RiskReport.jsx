import React, { useState } from 'react';
import { 
  ShieldCheck, AlertTriangle, ShieldAlert, Download, 
  CheckCircle, AlertCircle, FileText, PhoneCall, Sparkles 
} from 'lucide-react';
import { scannerService } from '../services/api';

export default function RiskReport({ result, scanType, submittedContent, t, lang }) {
  const [downloading, setDownloading] = useState(false);
  const [downloadError, setDownloadError] = useState('');

  if (!result) return null;

  const score = result.risk_score !== undefined ? result.risk_score : 0;
  const level = (result.risk_level || 'low').toLowerCase();

  // Color mappings
  let strokeColor = '#10b981'; // green
  let badgeBg = 'bg-emerald-500/15 border-emerald-500/30 text-emerald-400';
  let Icon = ShieldCheck;
  let verdictText = t.report.safeVerdict;

  if (level === 'medium') {
    strokeColor = '#f59e0b'; // amber
    badgeBg = 'bg-amber-500/15 border-amber-500/30 text-amber-400';
    Icon = AlertTriangle;
    verdictText = t.report.cautionVerdict;
  } else if (level === 'high') {
    strokeColor = '#f43f5e'; // rose/red
    badgeBg = 'bg-rose-500/15 border-rose-500/30 text-rose-400';
    Icon = ShieldAlert;
    verdictText = t.report.dangerVerdict;
  }

  // Bilingual text selection
  const explanation = (lang === 'hi' && result.explanation_hi) ? result.explanation_hi : result.explanation;
  const threats = (lang === 'hi' && result.detected_threats_hi) 
    ? result.detected_threats_hi 
    : (result.detected_threats || result.flags || (result.verdict ? [result.verdict] : []));
  const recommendations = (lang === 'hi' && result.recommendations_hi) ? result.recommendations_hi : (result.recommendations || []);

  const handleDownloadPdf = async () => {
    setDownloading(true);
    setDownloadError('');
    try {
      const response = await scannerService.downloadPdf({
        scan_id: result.scan_id ? `TSA-${result.scan_id}` : 'TSA-ONLINE',
        scan_type: scanType || 'security_audit',
        submitted_content: submittedContent || 'Analyzed digital content snippet',
        analysis_result: result
      });

      // Trigger file download in browser
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `TrustShield_Report_${result.scan_id || 'scan'}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('PDF Download failed', err);
      setDownloadError('Could not generate PDF report. Please try again.');
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="mt-8 rounded-2xl bg-gradient-to-b from-[#0d1635] to-[#0a0e1a] border border-slate-800 p-6 sm:p-8 shadow-2xl relative overflow-hidden">
      {/* Background ambient glow */}
      <div 
        className="absolute -top-24 -right-24 w-72 h-72 rounded-full blur-3xl pointer-events-none opacity-20"
        style={{ backgroundColor: strokeColor }}
      />

      <div className="relative z-10 space-y-6">
        
        {/* Top Header: Score Gauge + Verdict Badge */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-6 pb-6 border-b border-slate-800">
          
          <div className="flex items-center gap-6">
            {/* Circular Gauge */}
            <div className="relative w-24 h-24 flex-shrink-0">
              <svg className="w-full h-full -rotate-90" viewBox="0 0 36 36">
                <path
                  className="text-slate-800"
                  strokeWidth="3.5"
                  stroke="currentColor"
                  fill="none"
                  d="M18 2.0845
                    a 15.9155 15.9155 0 0 1 0 31.831
                    a 15.9155 15.9155 0 0 1 0 -31.831"
                />
                <path
                  strokeDasharray={`${score}, 100`}
                  stroke={strokeColor}
                  strokeWidth="3.5"
                  strokeLinecap="round"
                  fill="none"
                  className="transition-all duration-1000 ease-out"
                  d="M18 2.0845
                    a 15.9155 15.9155 0 0 1 0 31.831
                    a 15.9155 15.9155 0 0 1 0 -31.831"
                />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-2xl font-extrabold text-white">{score}</span>
                <span className="text-[9px] font-bold text-slate-400 uppercase tracking-wider">/ 100</span>
              </div>
            </div>

            {/* Verdict & Category */}
            <div>
              <div className="text-xs font-mono font-semibold text-slate-400 uppercase tracking-wider">
                {t.report.riskGaugeTitle}
              </div>
              <div className="flex items-center gap-2 mt-1">
                <span className={`px-3 py-1 rounded-full border text-xs font-bold uppercase tracking-wide flex items-center gap-1.5 ${badgeBg}`}>
                  <Icon className="w-4 h-4" />
                  {verdictText}
                </span>
                {result.threat_category && (
                  <span className="hidden md:inline-block px-2.5 py-1 rounded-md bg-slate-800 text-slate-300 text-xs font-medium">
                    {result.threat_category}
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-400 mt-1">
                {t.report.confidence}: <strong className="text-slate-200">{Math.round((result.confidence_score || 0.9) * 100)}%</strong>
              </p>
            </div>
          </div>

          {/* Action Buttons: PDF Report & Helpline */}
          <div className="flex flex-col sm:flex-row items-center gap-3 w-full sm:w-auto">
            <button
              onClick={handleDownloadPdf}
              disabled={downloading}
              className="w-full sm:w-auto px-4 py-2.5 rounded-xl bg-blue-600/20 hover:bg-blue-600/30 border border-blue-500/40 text-blue-300 hover:text-white text-xs font-semibold flex items-center justify-center gap-2 transition-all shadow-sm"
            >
              <Download className={`w-4 h-4 ${downloading ? 'animate-bounce' : ''}`} />
              <span>{downloading ? t.report.generatingPdf : t.report.downloadPdf}</span>
            </button>

            {level === 'high' && (
              <a
                href="tel:1930"
                className="w-full sm:w-auto px-4 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold flex items-center justify-center gap-1.5 shadow-lg shadow-rose-900/40 transition-all animate-pulse"
              >
                <PhoneCall className="w-4 h-4" />
                <span>Dial Helpline 1930</span>
              </a>
            )}
          </div>

        </div>

        {downloadError && (
          <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs text-center">
            {downloadError}
          </div>
        )}

        {/* AI Insight Pill if available */}
        {result.ai_synthesized_insight && (
          <div className="p-3.5 rounded-xl bg-cyan-950/30 border border-cyan-800/40 flex items-start gap-3">
            <Sparkles className="w-4 h-4 text-cyan-400 flex-shrink-0 mt-0.5" />
            <div className="text-xs text-cyan-200/90 leading-relaxed">
              <strong className="text-cyan-300">AI Threat Intelligence:</strong> {result.ai_synthesized_insight}
            </div>
          </div>
        )}

        {/* Red Flags / Indicators Grid */}
        <div>
          <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-3 flex items-center gap-1.5">
            <AlertCircle className="w-4 h-4 text-blue-400" />
            {t.report.flagsTitle}
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {threats.length > 0 ? (
              threats.map((flag, idx) => (
                <div 
                  key={idx} 
                  className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-xs text-slate-200 flex items-start gap-2.5"
                >
                  <span className="w-1.5 h-1.5 rounded-full bg-blue-400 mt-1.5 flex-shrink-0" />
                  <span>{flag}</span>
                </div>
              ))
            ) : (
              <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-400">
                No aggressive red flags or fraud signatures detected.
              </div>
            )}
          </div>
        </div>

        {/* Detailed Explanation */}
        {explanation && (
          <div>
            <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2">
              {t.report.explanationTitle}
            </h4>
            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-300 leading-relaxed">
              {explanation}
            </div>
          </div>
        )}

        {/* Actionable Recommendations */}
        {recommendations.length > 0 && (
          <div>
            <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-3 flex items-center gap-1.5">
              <CheckCircle className="w-4 h-4 text-emerald-400" />
              {t.report.recommendationsTitle}
            </h4>
            <ul className="space-y-2">
              {recommendations.map((rec, idx) => (
                <li 
                  key={idx}
                  className="flex items-start gap-2 text-xs text-slate-300 p-2.5 rounded-lg bg-emerald-950/20 border border-emerald-900/30"
                >
                  <CheckCircle className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Highlighted Phrases if available */}
        {result.highlighted_phrases && result.highlighted_phrases.length > 0 && (
          <div className="pt-2">
            <span className="text-[11px] font-semibold text-slate-400 mr-2">Flagged Trigger Phrases:</span>
            <div className="inline-flex flex-wrap gap-1.5 mt-1">
              {result.highlighted_phrases.map((phrase, idx) => (
                <span 
                  key={idx}
                  className="px-2 py-0.5 rounded bg-rose-500/10 border border-rose-500/30 text-rose-300 text-[10px] font-mono"
                >
                  "{phrase}"
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Safe Browsing status note if present */}
        {result.safe_browsing_status && result.safe_browsing_status !== 'not_configured' && (
          <div className="text-[11px] text-slate-500 border-t border-slate-800/80 pt-3">
            Google Safe Browsing Status: <span className="text-slate-300 font-mono">{result.safe_browsing_status}</span>
          </div>
        )}

      </div>
    </div>
  );
}

