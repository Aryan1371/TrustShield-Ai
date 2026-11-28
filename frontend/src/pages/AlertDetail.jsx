import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { 
  ArrowLeft, ShieldAlert, AlertTriangle, CheckCircle, 
  ExternalLink, ChevronDown, ChevronUp, RefreshCw, Info 
} from 'lucide-react';
import { alertService } from '../services/api';

export default function AlertDetail({ t, lang }) {
  const { id } = useParams();
  const [alert, setAlert] = useState(null);
  const [loading, setLoading] = useState(true);
  const [expandedSections, setExpandedSections] = useState({
    howItWorks: true,
    warnings: true,
    prevention: true,
  });

  useEffect(() => {
    const fetchAlert = async () => {
      setLoading(true);
      try {
        const res = await alertService.getAlertDetail(id);
        setAlert(res.data);
      } catch (err) {
        console.error('Failed to fetch alert', err);
      } finally {
        setLoading(false);
      }
    };
    fetchAlert();
  }, [id]);

  const toggleSection = (key) => {
    setExpandedSections(prev => ({ ...prev, [key]: !prev[key] }));
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center">
        <RefreshCw className="w-8 h-8 animate-spin text-blue-400 mx-auto" />
      </div>
    );
  }

  if (!alert) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center space-y-4">
        <ShieldAlert className="w-12 h-12 text-slate-600 mx-auto" />
        <h2 className="text-xl font-bold text-white">Advisory Not Found</h2>
        <Link to="/alerts" className="inline-block px-4 py-2 rounded-xl bg-blue-600 text-white text-xs font-semibold">
          ← Back to Alerts
        </Link>
      </div>
    );
  }

  const riskColors = {
    high: { bg: 'bg-rose-500/15', text: 'text-rose-400', border: 'border-rose-500/30' },
    medium: { bg: 'bg-amber-500/15', text: 'text-amber-400', border: 'border-amber-500/30' },
    low: { bg: 'bg-emerald-500/15', text: 'text-emerald-400', border: 'border-emerald-500/30' },
  };
  const rc = riskColors[alert.risk_level] || riskColors.high;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

      {/* Back Navigation */}
      <Link
        to="/alerts"
        className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-blue-400 transition-colors mb-6"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to Scam Alerts Registry
      </Link>

      {/* Alert Header Card */}
      <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-6 sm:p-8 shadow-2xl mb-8">
        <div className="flex flex-wrap items-center gap-3 mb-4">
          <span className={`px-3 py-1 rounded-full text-[11px] font-bold uppercase border ${rc.bg} ${rc.text} ${rc.border}`}>
            {alert.risk_level} risk
          </span>
          <span className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 text-[11px] font-semibold">
            {alert.category}
          </span>
        </div>

        <h1 className="text-2xl sm:text-3xl font-extrabold text-white mb-3 leading-tight">
          {alert.title}
        </h1>

        <p className="text-sm text-slate-300 leading-relaxed">
          {alert.description}
        </p>
      </div>

      {/* Collapsible Sections */}
      <div className="space-y-4">

        {/* How It Works */}
        <div className="bg-[#0d1635] border border-slate-800 rounded-2xl overflow-hidden">
          <button
            onClick={() => toggleSection('howItWorks')}
            className="w-full flex items-center justify-between p-5 text-left hover:bg-slate-800/30 transition-colors"
          >
            <div className="flex items-center gap-2.5">
              <Info className="w-5 h-5 text-blue-400" />
              <span className="text-sm font-bold text-white">{t.alerts.howItWorks}</span>
            </div>
            {expandedSections.howItWorks ? <ChevronUp className="w-5 h-5 text-slate-400" /> : <ChevronDown className="w-5 h-5 text-slate-400" />}
          </button>
          {expandedSections.howItWorks && (
            <div className="px-5 pb-5 border-t border-slate-800">
              <p className="text-xs text-slate-300 leading-relaxed pt-4">
                {alert.how_it_works}
              </p>
            </div>
          )}
        </div>

        {/* Warning Signs */}
        <div className="bg-[#0d1635] border border-slate-800 rounded-2xl overflow-hidden">
          <button
            onClick={() => toggleSection('warnings')}
            className="w-full flex items-center justify-between p-5 text-left hover:bg-slate-800/30 transition-colors"
          >
            <div className="flex items-center gap-2.5">
              <AlertTriangle className="w-5 h-5 text-amber-400" />
              <span className="text-sm font-bold text-white">{t.alerts.warningSigns}</span>
            </div>
            {expandedSections.warnings ? <ChevronUp className="w-5 h-5 text-slate-400" /> : <ChevronDown className="w-5 h-5 text-slate-400" />}
          </button>
          {expandedSections.warnings && (
            <div className="px-5 pb-5 border-t border-slate-800">
              <ul className="space-y-2.5 pt-4">
                {(alert.warning_signs || []).map((sign, idx) => (
                  <li key={idx} className="flex items-start gap-2.5 text-xs text-slate-300">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-400 mt-1.5 flex-shrink-0" />
                    {sign}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Prevention Tips */}
        <div className="bg-[#0d1635] border border-slate-800 rounded-2xl overflow-hidden">
          <button
            onClick={() => toggleSection('prevention')}
            className="w-full flex items-center justify-between p-5 text-left hover:bg-slate-800/30 transition-colors"
          >
            <div className="flex items-center gap-2.5">
              <CheckCircle className="w-5 h-5 text-emerald-400" />
              <span className="text-sm font-bold text-white">{t.alerts.prevention}</span>
            </div>
            {expandedSections.prevention ? <ChevronUp className="w-5 h-5 text-slate-400" /> : <ChevronDown className="w-5 h-5 text-slate-400" />}
          </button>
          {expandedSections.prevention && (
            <div className="px-5 pb-5 border-t border-slate-800">
              <ul className="space-y-2.5 pt-4">
                {(alert.prevention_tips || []).map((tip, idx) => (
                  <li key={idx} className="flex items-start gap-2.5 text-xs text-emerald-300/90">
                    <CheckCircle className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                    {tip}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

      </div>

      {/* Source & Reference */}
      {(alert.source_name || alert.source_url) && (
        <div className="mt-6 p-4 bg-[#0d1635] border border-slate-800 rounded-2xl flex items-center justify-between">
          <div>
            <div className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-0.5">
              {t.alerts.officialSource}
            </div>
            <span className="text-xs text-slate-200 font-medium">{alert.source_name}</span>
          </div>
          {alert.source_url && (
            <a
              href={alert.source_url}
              target="_blank"
              rel="noreferrer"
              className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium flex items-center gap-1.5 transition-colors"
            >
              Visit Source
              <ExternalLink className="w-3.5 h-3.5" />
            </a>
          )}
        </div>
      )}

    </div>
  );
}

