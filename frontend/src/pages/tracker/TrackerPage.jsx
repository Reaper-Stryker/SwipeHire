import { useCallback, useEffect, useState } from 'react';
import { applicationsService } from '../../services/api';
import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';

const STATUSES = ['saved', 'applied', 'interviewing', 'offer', 'rejected'];
const label = (value) => value.charAt(0).toUpperCase() + value.slice(1);

export default function TrackerPage() {
  const [items, setItems] = useState([]);
  const [counts, setCounts] = useState({});
  const [loading, setLoading] = useState(true);
  const [savingId, setSavingId] = useState('');
  const [loadFailed, setLoadFailed] = useState(false);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setLoadFailed(false);
    setError('');
    try {
      const response = await applicationsService.list();
      const data = response.data?.data || {};
      setItems(data.items || []);
      setCounts(data.status_counts || {});
    } catch (err) {
      setLoadFailed(true);
      setError(err.response?.data?.message || 'Could not load your tracked jobs.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const update = async (item, patch) => {
    setSavingId(item.id);
    setError('');
    try {
      await applicationsService.update(item.id, patch);
      await load();
    } catch (err) {
      setError(err.response?.data?.message || 'Could not update this application.');
    } finally {
      setSavingId('');
    }
  };

  return (
    <div>
      <PageHeader title="Application Tracker" subtitle="Keep saved jobs and application progress in one place." />
      {error && <div role="alert" className="mb-4 rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-sm text-rose-300">{error}</div>}
      {loading ? (
        <Card role="status">Loading your applications…</Card>
      ) : loadFailed ? (
        <button type="button" onClick={load} className="text-indigo-300">Retry</button>
      ) : items.length === 0 ? (
        <Card className="py-12 text-center">
          <h2 className="font-semibold text-white">Your tracker is empty</h2>
          <p className="mt-2 text-sm text-slate-400">Save a job here to keep track of its application status and notes.</p>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
          {STATUSES.map((status) => {
            const group = items.filter((item) => item.status === status);
            return (
              <section key={status} aria-label={`${label(status)} applications`}>
                <div className="mb-3 flex items-center justify-between">
                  <h2 className="text-sm font-semibold text-white">{label(status)}</h2>
                  <Badge>{counts[status] ?? group.length}</Badge>
                </div>
                <div className="space-y-3">
                  {group.map((item) => (
                    <Card key={item.id} className="p-4">
                      <h3 className="font-semibold text-white">{item.job?.title || 'Job listing unavailable'}</h3>
                      <p className="mt-1 text-sm text-slate-300">{item.job?.company || 'Unknown company'}</p>
                      <p className="mt-1 text-xs text-slate-400">{item.job?.location || 'Location not provided'}</p>
                      {item.match_score != null && <p className="mt-2 text-xs text-indigo-300">Match {Math.round(item.match_score)}%</p>}
                      <label className="mt-3 block text-xs text-slate-400">
                        Status
                        <select aria-label={`Status for ${item.job?.title || 'job'}`} value={item.status}
                          disabled={Boolean(savingId)} onChange={(event) => update(item, { status: event.target.value })}
                          className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2 py-2 text-sm text-white">
                          {STATUSES.map((option) => <option key={option} value={option}>{label(option)}</option>)}
                        </select>
                      </label>
                      <form onSubmit={(event) => {
                        event.preventDefault();
                        update(item, { notes: new FormData(event.currentTarget).get('notes') });
                      }}>
                      <label className="mt-3 block text-xs text-slate-400">
                        Notes
                        <textarea name="notes" disabled={Boolean(savingId)} aria-label={`Notes for ${item.job?.title || 'job'}`} defaultValue={item.notes || ''}
                          key={`${item.id}-${item.updated_at}`} rows="3" maxLength="5000"
                          className="mt-1 w-full resize-y rounded-lg border border-slate-700 bg-slate-950 px-2 py-2 text-sm text-white" />
                      </label>
                      <button type="submit" disabled={Boolean(savingId)}
                        className="mt-2 rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-200 disabled:opacity-50">
                        {savingId === item.id ? 'Saving…' : 'Save notes'}
                      </button>
                      </form>
                    </Card>
                  ))}
                  {group.length === 0 && <p className="rounded-xl border border-dashed border-slate-800 p-4 text-xs text-slate-500">No {status} jobs.</p>}
                </div>
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
