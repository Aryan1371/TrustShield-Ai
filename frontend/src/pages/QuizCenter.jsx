import React, { useState, useEffect } from 'react';
import { 
  Brain, Trophy, CheckCircle2, XCircle, ArrowRight, 
  RefreshCw, Sparkles, Award, ChevronRight, Info 
} from 'lucide-react';
import { quizService } from '../services/api';

export default function QuizCenter({ t, lang }) {
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedDifficulty, setSelectedDifficulty] = useState('all');
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [userAnswers, setUserAnswers] = useState([]);
  const [phase, setPhase] = useState('setup'); // 'setup', 'playing', 'results'
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchCategories();
  }, []);

  const fetchCategories = async () => {
    try {
      const res = await quizService.getCategories();
      setCategories(res.data.categories || []);
    } catch (err) {
      console.error('Failed to fetch quiz categories', err);
    }
  };

  const startQuiz = async () => {
    setLoading(true);
    setError('');
    try {
      const params = {};
      if (selectedCategory !== 'all') params.category = selectedCategory;
      if (selectedDifficulty !== 'all') params.difficulty = selectedDifficulty;
      params.limit = 10;

      const res = await quizService.getQuestions(params);
      const qs = res.data.questions || [];
      if (qs.length === 0) {
        setError('No quiz questions found for the selected category/difficulty. Try different filters.');
        return;
      }
      setQuestions(qs);
      setCurrentIndex(0);
      setSelectedAnswer(null);
      setUserAnswers([]);
      setResults(null);
      setPhase('playing');
    } catch (err) {
      console.error('Failed to fetch quiz questions', err);
      setError('Could not load quiz questions. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const confirmAnswer = () => {
    if (selectedAnswer === null) return;
    const updated = [...userAnswers, {
      question_id: questions[currentIndex].id,
      selected_answer: selectedAnswer
    }];
    setUserAnswers(updated);
    setSelectedAnswer(null);

    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1);
    }
  };

  const submitQuiz = async () => {
    // Add current answer if not yet added
    let finalAnswers = [...userAnswers];
    if (selectedAnswer !== null && finalAnswers.length < questions.length) {
      finalAnswers.push({
        question_id: questions[currentIndex].id,
        selected_answer: selectedAnswer
      });
    }

    setLoading(true);
    try {
      const res = await quizService.submitQuiz(finalAnswers);
      setResults(res.data);
      setPhase('results');
    } catch (err) {
      console.error('Failed to submit quiz', err);
      setError('Could not submit quiz. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const resetQuiz = () => {
    setPhase('setup');
    setQuestions([]);
    setCurrentIndex(0);
    setSelectedAnswer(null);
    setUserAnswers([]);
    setResults(null);
    setError('');
  };

  const isLastQuestion = currentIndex === questions.length - 1;
  const currentQ = questions[currentIndex];
  const answeredCount = userAnswers.length;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

      {/* Header */}
      <div className="text-center space-y-3 mb-10">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/10 border border-purple-500/30 text-purple-400 text-xs font-semibold">
          <Brain className="w-3.5 h-3.5" />
          <span>Interactive Assessment</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-white">
          {t.quiz.title}
        </h1>
        <p className="text-sm text-slate-400 max-w-xl mx-auto">
          {t.quiz.subtitle}
        </p>
      </div>

      {error && (
        <div className="mb-6 p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs text-center">
          {error}
        </div>
      )}

      {/* PHASE 1: SETUP */}
      {phase === 'setup' && (
        <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-8 shadow-2xl max-w-lg mx-auto space-y-6">
          <div className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-slate-300 mb-2 uppercase tracking-wider">
                {t.quiz.categoryLabel}
              </label>
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="w-full bg-[#0a0e1a] border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500 transition-colors"
              >
                <option value="all">All Categories</option>
                {categories.map((cat) => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-300 mb-2 uppercase tracking-wider">
                {t.quiz.difficultyLabel}
              </label>
              <div className="grid grid-cols-3 gap-2">
                {['all', 'Beginner', 'Intermediate', 'Advanced'].filter(d => d !== 'all' || true).map(diff => (
                  <button
                    key={diff}
                    onClick={() => setSelectedDifficulty(diff)}
                    className={`py-2 px-3 rounded-xl text-xs font-semibold transition-all border ${
                      selectedDifficulty === diff
                        ? 'bg-blue-600/20 border-blue-500/60 text-blue-300'
                        : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-white hover:border-slate-700'
                    }`}
                  >
                    {diff === 'all' ? 'All Levels' : diff}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <button
            onClick={startQuiz}
            disabled={loading}
            className="w-full py-3.5 rounded-2xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-xl shadow-purple-600/25 transition-all disabled:opacity-50"
          >
            {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
            <span>{loading ? 'Loading...' : t.quiz.startQuiz}</span>
          </button>
        </div>
      )}

      {/* PHASE 2: PLAYING */}
      {phase === 'playing' && currentQ && (
        <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-6 sm:p-8 shadow-2xl space-y-6">
          
          {/* Progress Bar */}
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span>{t.quiz.questionProgress} {currentIndex + 1} {t.quiz.of} {questions.length}</span>
              <span className="font-mono">{answeredCount}/{questions.length} answered</span>
            </div>
            <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-blue-500 to-purple-500 rounded-full transition-all duration-500"
                style={{ width: `${((currentIndex + 1) / questions.length) * 100}%` }}
              />
            </div>
          </div>

          {/* Category + Difficulty Badge */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 text-[11px] font-semibold">
              {currentQ.category}
            </span>
            <span className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold border ${
              currentQ.difficulty === 'Advanced' 
                ? 'bg-rose-500/10 border-rose-500/30 text-rose-300' 
                : currentQ.difficulty === 'Intermediate'
                ? 'bg-amber-500/10 border-amber-500/30 text-amber-300'
                : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300'
            }`}>
              {currentQ.difficulty}
            </span>
          </div>

          {/* Question Text */}
          <div className="text-base sm:text-lg font-semibold text-white leading-relaxed">
            {currentQ.question}
          </div>

          {/* Answer Options */}
          <div className="space-y-3">
            {(currentQ.options || []).map((option, idx) => (
              <button
                key={idx}
                onClick={() => setSelectedAnswer(idx)}
                className={`w-full text-left p-4 rounded-2xl border transition-all text-sm ${
                  selectedAnswer === idx
                    ? 'bg-blue-600/15 border-blue-500/60 text-white ring-1 ring-blue-500/40'
                    : 'bg-slate-900/80 border-slate-800 text-slate-300 hover:border-slate-700 hover:text-white'
                }`}
              >
                <div className="flex items-start gap-3">
                  <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center flex-shrink-0 mt-0.5 ${
                    selectedAnswer === idx ? 'border-blue-500 bg-blue-600' : 'border-slate-600'
                  }`}>
                    {selectedAnswer === idx && (
                      <div className="w-2.5 h-2.5 rounded-full bg-white" />
                    )}
                  </div>
                  <span className="leading-relaxed">{option}</span>
                </div>
              </button>
            ))}
          </div>

          {/* Action Buttons */}
          <div className="flex items-center justify-between pt-4 border-t border-slate-800">
            <button
              onClick={resetQuiz}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold transition-colors"
            >
              Exit Quiz
            </button>

            {isLastQuestion ? (
              <button
                onClick={submitQuiz}
                disabled={selectedAnswer === null || loading}
                className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold text-xs flex items-center gap-2 shadow-lg disabled:opacity-50 transition-all"
              >
                {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Trophy className="w-4 h-4" />}
                <span>{t.quiz.finishQuiz}</span>
              </button>
            ) : (
              <button
                onClick={confirmAnswer}
                disabled={selectedAnswer === null}
                className="px-6 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs flex items-center gap-2 shadow-lg disabled:opacity-50 transition-all"
              >
                <span>{t.quiz.nextQuestion}</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      )}

      {/* PHASE 3: RESULTS */}
      {phase === 'results' && results && (
        <div className="bg-[#0d1635] border border-slate-800 rounded-3xl p-6 sm:p-8 shadow-2xl space-y-8">
          
          {/* Score Header & Badge */}
          <div className="text-center space-y-4 pb-6 border-b border-slate-800">
            <div className="relative w-28 h-28 mx-auto">
              <svg className="w-full h-full -rotate-90" viewBox="0 0 36 36">
                <path
                  className="text-slate-800"
                  strokeWidth="3.5"
                  stroke="currentColor"
                  fill="none"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
                <path
                  strokeDasharray={`${results.percentage}, 100`}
                  stroke={results.percentage >= 85 ? '#10b981' : results.percentage >= 60 ? '#f59e0b' : '#f43f5e'}
                  strokeWidth="3.5"
                  strokeLinecap="round"
                  fill="none"
                  className="transition-all duration-1000"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-3xl font-black text-white">{results.percentage}%</span>
              </div>
            </div>

            <div>
              <h2 className="text-xl font-bold text-white">{t.quiz.scoreTitle}</h2>
              <p className="text-sm text-slate-400">{results.score} / {results.total} correct</p>
            </div>

            <div className="inline-flex items-center gap-2 px-5 py-2.5 rounded-2xl bg-gradient-to-r from-amber-500/15 to-yellow-500/15 border border-amber-500/30 text-amber-300 text-sm font-bold">
              <Award className="w-5 h-5" />
              <div>
                <div>{t.quiz.badgeEarned}: {results.badge}</div>
                <div className="text-xs font-normal text-amber-400/80 mt-0.5">{results.badge_description}</div>
              </div>
            </div>
          </div>

          {/* Detailed Breakdown */}
          <div className="space-y-4">
            <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">
              Question-by-Question Review
            </h3>
            {(results.breakdown || []).map((item, idx) => (
              <div
                key={idx}
                className={`p-4 rounded-2xl border ${
                  item.is_correct
                    ? 'bg-emerald-950/20 border-emerald-800/40'
                    : 'bg-rose-950/20 border-rose-800/40'
                }`}
              >
                <div className="flex items-start gap-3">
                  {item.is_correct ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
                  ) : (
                    <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0 mt-0.5" />
                  )}
                  <div className="flex-1 space-y-2">
                    <p className="text-xs font-semibold text-white leading-relaxed">
                      Q{idx + 1}: {item.question}
                    </p>
                    <div className="flex flex-wrap items-center gap-2 text-[11px]">
                      <span className={`px-2 py-0.5 rounded ${
                        item.is_correct ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'
                      }`}>
                        Your Answer: {item.options?.[item.selected_answer] || `Option ${item.selected_answer}`}
                      </span>
                      {!item.is_correct && (
                        <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300">
                          Correct: {item.options?.[item.correct_answer] || `Option ${item.correct_answer}`}
                        </span>
                      )}
                    </div>
                    <div className="flex items-start gap-1.5 mt-1 text-[11px] text-slate-400 leading-relaxed">
                      <Info className="w-3.5 h-3.5 text-blue-400 mt-0.5 flex-shrink-0" />
                      <span>{t.quiz.explanation}: {item.explanation}</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Retake Button */}
          <div className="text-center pt-4 border-t border-slate-800">
            <button
              onClick={resetQuiz}
              className="px-8 py-3 rounded-2xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-bold text-sm flex items-center gap-2 mx-auto shadow-xl shadow-purple-600/25 transition-all"
            >
              <RefreshCw className="w-4 h-4" />
              <span>{t.quiz.retake}</span>
            </button>
          </div>

        </div>
      )}

    </div>
  );
}

