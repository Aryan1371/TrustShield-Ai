import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  FileText, Eye, Trash2, RefreshCw, Image as ImageIcon, 
  CheckCircle2, Clock, XCircle, AlertTriangle, X 
} from 'lucide-react';
import { communityService } from '../services/api';

const statusColors = {
  Submitted: 'bg-blue-500/15 text-blue-400 border-blue-500/30',
  'Under Review': 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  Verified: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  Dismissed: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
};

const statusIcons = {
  Submitted: Clock,
  'Under Review': AlertTriangle,
  Verified: CheckCircle2,
  Dismissed: XCircle,
};

export default function MyReports({ user, t, lang }) {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);

  const fetchReports = async () => {
    setLoading(true);
    try {
      const res = await communityService.getMyReports();
      setReports(res.data || []);
    } catch (err) {
      console.error('Error fetching reports', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user) fetchReports();
  }, [user]);

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this report? This cannot be undone.')) return;
    try {
      await communityService.deleteReport(id);
      setReports(prev => prev.filter(r => r.id !== id));
    } catch (err) {
      console.error('Delete failed', err);
    }
  };

  const handleViewAttachment = async (id) => {
    setPreviewLoading(true);
    try {
      const res = await communityService.getAttachmentBlob(id);
      const url = URL.createObjectURL(res.data);
      setPreviewUrl(url);
    } catch (err) {
      console.error('Attachment fetch failed', err);
      alert('Could not load attachment. Access may be restricted.');
    } finally {
      setPreviewLoading(false);
    }
  };

  if (!user) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-20 text-center space-y-4">
        <FileText className="w-12 h-12 text-slate-600 mx-auto" />
        <h2 className="text-xl font-bold text-white">Sign In Required</h2>
        <p className="text-xs text-slate-400">Log in to view your submitted scam reports and track moderation status.</p>
        <Link to="/login" className="inline-block px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs">
          Sign In Now
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white flex items-center gap-2.5">
            <FileText className="w-7 h-7 text-blue-400" />
            {t.myReports.title}
          </h1>
          <p className="text-xs text-slate-400 mt-1">{t.myReports.subtitle}</p>
        </div>
        <button
          onClick={fetchReports}
          className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      {/* Attachment Preview Modal */}
      {previewUrl && (
        <div className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4" onClick={() => { setPreviewUrl(null); }}>
          <div className="relative max-w-2xl max-h-[85vh]" onClick={e => e.stopPropagation()}>
            <button onClick={() => setPreviewUrl(null)} className="absolute -top-3 -right-3 p-2 bg-slate-800 rounded-full text-white hover:bg-slate-700 z-10">
              <X className="w-5 h-5" />
            </button>
            <img src={previewUrl} alt="Evidence Screenshot" className="max-w-full max-h-[80vh] object-contain rounded-2xl border border-slate-700 shadow-2xl" />
          </div>
        </div>
      )}

      {loading ? (
        <div className="py-20 text-center">
          <RefreshCw className="w-8 h-8 animate-spin text-blue-400 mx-auto" />
          <p className="text-xs text-slate-400 mt-3">Loading your reports...</p>
        </div>
      ) : reports.length === 0 ? (
        <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-12 text-center space-y-3">
          <FileText className="w-10 h-10 text-slate-600 mx-auto" />
          <h3 className="text-base font-bold text-white">{t.myReports.empty}</h3>
          <Link to="/report-scam" className="inline-block px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold">
            File a New Report
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {reports.map(report => {
            const StatusIcon = statusIcons[report.status] || Clock;
            return (
              <div key={report.id} className="bg-[#0d1635] border border-slate-800 rounded-2xl p-5 hover:border-slate-700 transition-colors">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-3">
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-xs text-cyan-400 font-bold bg-cyan-500/10 px-2.5 py-1 rounded-lg border border-cyan-500/30">
                      {report.reference_id}
                    </span>
                    <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-bold border ${statusColors[report.status] || statusColors.Submitted}`}>
                      <StatusIcon className="w-3 h-3" />
                      {report.status}
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-500">
                    {new Date(report.created_at).toLocaleDateString()} · {report.category}
                  </span>
                </div>

                <p className="text-xs text-slate-300 leading-relaxed line-clamp-3 mb-3">
                  {report.description}
                </p>

                {report.moderation_notes && (
                  <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-xs text-slate-400 mb-3">
                    <strong className="text-slate-200">{t.myReports.notes}:</strong> {report.moderation_notes}
                  </div>
                )}

                <div className="flex items-center gap-3 pt-2 border-t border-slate-800/80">
                  {report.screenshot_filename && (
                    <button
                      onClick={() => handleViewAttachment(report.id)}
                      className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-medium transition-colors"
                    >
                      <ImageIcon className="w-3.5 h-3.5 text-blue-400" />
                      {t.myReports.viewAttachment}
                    </button>
                  )}
                  <button
                    onClick={() => handleDelete(report.id)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg hover:bg-rose-500/10 text-slate-500 hover:text-rose-400 text-[11px] font-medium transition-colors ml-auto"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    Delete
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

    </div>
  );
}

