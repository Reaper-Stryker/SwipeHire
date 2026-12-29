import { useCallback, useEffect, useState } from 'react';
import { ArrowLeft, ArrowRight, Briefcase, MapPin, RotateCcw } from 'lucide-react';
import PageHeader from '../components/common/PageHeader';
import Card from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import { matchingService, swipeService } from '../services/api';

export default function SwipeJobs() {
  const [jobs, setJobs] = useState([]);
  const [history, setHistory] = useState([]);
  const [counts, setCounts] = useState({ like_count: 0, pass_count: 0 });
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [recommendations, summary, swipes] = await Promise.all([
        matchingService.recommended({ page: 1, limit: 30 }),
        swipeService.getSummary(),
        swipeService.list(),
      ]);
      setJobs(recommendations.data?.data?.items || []);
      setCounts(summary.data?.data || { like_count: 0, pass_count: 0 });
      setHistory(swipes.data?.data?.items || []);
    } catch (err) {
      setJobs([]);
      setError(err.response?.data?.message || 'Unable to load recommendations.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const act = async (direction) => {
    const job = jobs[0];
    if (!job || busy) return;
    setBusy(true);
    setError('');
    setFeedback(direction === 'right' ? 'Liked' : 'Passed');
    try {
      await swipeService.record(job.id, direction);
      await load();
    } catch (err) {
      setError(err.response?.data?.message || 'Could not save your swipe.');
    } finally {
      setBusy(false);
      setFeedback('');
    }
  };

  const undo = async () => {
    const last = history.at(-1);
    if (!last || busy) return;
    setBusy(true);
    setError('');
    try {
      await swipeService.undo(last.job_id);
      await load();
    } catch (err) {
      setError(err.response?.data?.message || 'Could not undo the last swipe.');
    } finally {
      setBusy(false);
    }
  };

  const job = jobs[0];
  return (
    <div>
      <PageHeader title="Swipe Jobs" subtitle="Review explainable matches and record your interest." />
      {error && <div role="alert" className="mb-4 rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-sm text-rose-300">{error}</div>}
      {loading ? <Card role="status">Loading recommendations…</Card> : error && !job ? (
        <button type="button" onClick={load} className="text-indigo-300">Retry</button>
      ) : job ? (
        <div className="mx-auto max-w-2xl">
          <Card className={`transition-transform duration-200 ${feedback === 'Liked' ? 'translate-x-3 rotate-1' : feedback === 'Passed' ? '-translate-x-3 -rotate-1' : ''}`}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div><h2 className="text-xl font-semibold text-white">{job.title}</h2><p className="mt-1 text-slate-300">{job.company}</p></div>
              <Badge variant="indigo">{job.match_category === "Not scored" ? job.match_category : `${Math.round(job.match_score)}% · ${job.match_category}`}</Badge>
            </div>
            <div className="mt-4 flex flex-wrap gap-3 text-sm text-slate-400">
              {job.location && <span className="inline-flex items-center gap-1"><MapPin size={15} />{job.location}</span>}
              {job.job_type && <Badge>{job.job_type.replaceAll('_', ' ')}</Badge>}
              {job.work_mode && <Badge>{job.work_mode}</Badge>}
            </div>
            {job.description && <p className="mt-4 text-sm leading-6 text-slate-300">{job.description}</p>}
            {job.required_skills?.length > 0 && <div className="mt-4 flex flex-wrap gap-2">{job.required_skills.map((skill) => <Badge key={skill}>{skill}</Badge>)}</div>}
            <div className="mt-5 rounded-xl bg-slate-950/70 p-4">
              <h3 className="text-sm font-semibold text-white">Why this match</h3>
              {job.reasons?.length ? <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-300">{job.reasons.map((reason, i) => <li key={`${i}-${reason}`}>{reason}</li>)}</ul> : <p className="mt-2 text-sm text-slate-400">No matching reasons are available.</p>}
            </div>
            {feedback && <p role="status" className="mt-3 text-indigo-300">{feedback}</p>}
            <div className="mt-6 flex flex-wrap items-center justify-between gap-3">
              <button type="button" onClick={undo} disabled={!history.length || busy} className="inline-flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-200 disabled:opacity-40"><RotateCcw size={16} />Undo</button>
              <div className="flex gap-3">
                <button type="button" onClick={() => act('left')} disabled={busy} aria-label="Pass on this job" className="inline-flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-200 disabled:opacity-50"><ArrowLeft size={16} />Pass</button>
                <button type="button" onClick={() => act('right')} disabled={busy} aria-label="Like this job" className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50">Like<ArrowRight size={16} /></button>
              </div>
            </div>
          </Card>
        </div>
      ) : (
        <Card className="py-12 text-center">
          <Briefcase className="mx-auto mb-3 text-slate-500" />
          <h2 className="font-semibold text-white">No more recommendations</h2>
          <p className="mt-2 text-sm text-slate-400">New jobs will appear here when they match your profile.</p>
          <button type="button" onClick={load} className="mt-4 rounded-lg border border-slate-700 px-4 py-2 text-sm text-white">Refresh</button>
        </Card>
      )}
      {!loading && !job && history.length > 0 && (
        <button type="button" onClick={undo} disabled={busy} className="mt-4 text-indigo-300">
          Undo last swipe
        </button>
      )}
      <div className="mt-5 flex justify-center gap-8 text-sm text-slate-400">
        <span>Likes: {counts.like_count}</span><span>Passes: {counts.pass_count}</span><span>Total: {(counts.like_count || 0) + (counts.pass_count || 0)}</span>
      </div>
    </div>
  );
}
