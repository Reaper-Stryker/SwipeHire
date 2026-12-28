import { useCallback, useEffect, useRef, useState } from 'react';
import {
  ArrowRight,
  ArrowLeft,
  RefreshCw,
  Search,
  SlidersHorizontal,
} from 'lucide-react';
import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';
import { swipeService, jobsService } from '../../services/api';

const EMPTY_FILTERS = {
  locations: [],
  job_types: [],
  work_modes: [],
  experience_levels: [],
  skills: [],
};

const formatLabel = (value) =>
  value
    ? value
        .replace(/_/g, ' ')
        .replace(/\b\w/g, (ch) => ch.toUpperCase())
    : '';

export default function SwipeJobs() {
  const [jobs, setJobs] = useState([]);
  const [filterOptions, setFilterOptions] = useState(EMPTY_FILTERS);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [currentIndex, setCurrentIndex] = useState(0);
  const [swipeActions, setSwipeActions] = useState<'like' | 'pass' | null>(null);
  const [swipeHistory, setSwipeHistory] = useState([]);
  const [likeCount, setLikeCount] = useState(0);
  const [passCount, setPassCount] = useState(0);
  const [isUndoing, setIsUndoing] = useState(false);

  const swipeRef = useRef(null);
  const undoRef = useRef(null);

  useEffect(() => {
    const loadRecommendedJobs = async () => {
      setIsLoading(true);
      setError('');
      try {
        const res = await jobsService.getRecommended();
        const data = res.data?.data;
        if (data && data.items) {
          setJobs(data.items);
          setLikeCount(data.like_count ?? 0);
          setPassCount(data.pass_count ?? 0);
        } else {
          setJobs([]);
        }
      } catch (err) {
        setError(
          err.response?.data?.message || 'Unable to load recommended jobs.'
        );
        setJobs([]);
      } finally {
        setIsLoading(false);
        setCurrentIndex(0);
      }
    };

    loadRecommendedJobs();
  }, []);

  useEffect(() => {
    // Initialize swipe actions state from history
    if (swipeHistory.length > 0 && currentIndex < swipeHistory.length) {
      const lastAction = swipeHistory[swipeHistory.length - 1];
      setSwipeActions(lastAction.action);
    }
  }, [swipeHistory, currentIndex]);

  const handleSwipe = useCallback(
    async (action: 'like' | 'pass') => {
      const job = jobs[currentIndex];
      if (!job) return;

      setSwipeActions(action);
      setIsUndoing(true);

      try {
        // Record the swipe action
        await swipeService.record(job.id, action);
        setLikeCount(prev => action === 'like' ? prev + 1 : prev);
        setPassCount(prev => action === 'pass' ? prev + 1 : prev);

        // Add to history
        setSwipeHistory(prev => [...prev, { jobId: job.id, action }]);

        // Move to next job
        setCurrentIndex(prev => prev + 1);

        // Load more if at the end
        if (currentIndex >= jobs.length - 1) {
          await loadRecommendedJobs();
        }
      } catch (err) {
        setError(
          err.response?.data?.message || 'Failed to record swipe action.'
        );
      } finally {
        setIsUndoing(false);
        setSwipeActions(null);
      }
    },
    [jobs, currentIndex, loadRecommendedJobs]
  );

  const handleUndo = useCallback(async () => {
    const lastSwipe = swipeHistory[swipeHistory.length - 1];
    if (!lastSwipe) return;

    setIsUndoing(true);

    try {
      await swipeService.undo(lastSwipe.jobId);
      setSwipeHistory(prev => prev.slice(0, -1));
      setCurrentIndex(Math.max(0, currentIndex - 1));
      setIsUndoing(false);
    } catch (err) {
      setError(
        err.response?.data?.message || 'Failed to undo swipe action.'
      );
      setIsUndoing(false);
    }
  }, [swipeHistory, currentIndex]);

  const renderJobCard = useCallback(
    (job, index) => {
      const isCurrent = index === currentIndex;
      const opacity = isCurrent ? 1 : 0.3;
      const transform = isCurrent
        ? `translateX(${swipeActions === 'like' ? '-150' : swipeActions === 'pass' ? '150' : 0}px) translateY(0)`
        : 'translateX(0) translateY(0)';

      return (
        <Card
          key={job.id}
          className={`flex flex-col justify-between transition-transform duration-300 ${
            isCurrent ? 'shadow-2xl' : 'shadow-none'
          }`}
          style={{ opacity, transform }}
        >
          <div className="mb-3 flex items-start justify-between gap-2">
            <div className="min-w-0">
              <h2 className="text-base font-semibold text-white">
                {job.title}
              </h2>
              <p className="mt-0.5 flex items-center gap-1.5 text-xs text-slate-400">
                <badge icon="Building2" text={job.company} />
              </p>
            </div>
            {job.work_mode && (
              <Badge variant="indigo">{formatLabel(job.work_mode)}</Badge>
            )}
          </div>

          <div className="mb-3 flex flex-wrap gap-2 text-xs text-slate-400">
            {job.location && (
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" /> {job.location}
              </span>
            )}
            {job.job_type && (
              <span className="inline-flex items-center gap-1">
                <Briefcase className="h-3.5 w-3.5" /> {formatLabel(job.job_type)}
              </span>
            )}
            {job.experience_level && (
              <Badge>{formatLabel(job.experience_level)}</Badge>
            )}
          </div>

          {job.description && (
            <p className="mb-3 line-clamp-3 text-xs text-slate-300">
              {job.description}
            </p>
          )}

          {job.required_skills?.length > 0 && (
            <div className="mb-4 flex flex-wrap gap-1.5">
              {job.required_skills.slice(0, 5).map((sk) => (
                <Badge key={sk} variant="default">
                  {sk}
                </Badge>
              ))}
            </div>
          )}

          <div className="mt-auto border-t border-slate-800 pt-3">
            <div className="flex items-center justify-between gap-2">
              <span className="truncate text-[11px] text-slate-500">
                Source: {job.source_name || 'Unknown'}
              </span>
              <div className="flex items-center gap-2">
                {isCurrent && !isUndoing && (
                  <>
                    <button
                      onClick={() => handleSwipe('like')}
                      className="inline-flex items-center gap-1 rounded-lg bg-indigo-600/20 px-3 py-1.5 text-xs font-medium text-indigo-300 transition hover:bg-indigo-600 hover:text-white"
                      aria-label="Like this job"
                    >
                      <ArrowRight className="h-4 w-4" />
                      Like
                    </button>
                    <button
                      onClick={() => handleSwipe('pass')}
                      className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
                      aria-label="Pass on this job"
                    >
                      <ArrowLeft className="h-4 w-4" />
                      Pass
                    </button>
                  </>
                )}
                {isUndoing && (
                  <RefreshCw
                    className="h-3.5 w-3.5 animate-spin"
                  />
                )}
                {swipeHistory.length > 0 && (
                  <button
                    onClick={handleUndo}
                    className="ml-2 inline-flex items-center gap-1 rounded-lg border border-indigo-600/20 px-2 py-1 text-xs font-medium text-indigo-300 hover:bg-indigo-600/10 transition"
                    aria-label="Undo last swipe"
                  >
                    <ArrowLeft className="h-3 w-3" />
                    Undo
                  </button>
                )}
              </div>
            </div>
          </div>
        </Card>
      );
    },
    [currentIndex, swipeActions, isUndoing, swipeHistory, jobs]
  );

  // Keyboard navigation
  const handleKeyDown = useCallback(
    (e) => {
      if (e.key === 'ArrowRight') {
        e.preventDefault();
        if (currentIndex < jobs.length) {
          handleSwipe('like');
        }
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        if (currentIndex < jobs.length) {
          handleSwipe('pass');
        }
      } else if (e.key === 'z' && e.ctrlKey) {
        e.preventDefault();
        handleUndo();
      }
    },
    [currentIndex, jobs, handleSwipe, handleUndo]
  );

  useEffect(() => {
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  // Show empty state when no jobs
  if (isLoading) {
    return (
      <div>
        <PageHeader
          title="Job Discovery"
          subtitle="Loading personalized job recommendations..."
        />
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((n) => (
            <Card key={n} className="animate-pulse">
              <div className="mb-3 h-5 w-2/3 rounded bg-slate-800" />
              <div className="mb-4 h-3.5 w-1/3 rounded bg-slate-800" />
              <div className="mb-2 h-3 w-full rounded bg-slate-800" />
              <div className="h-3 w-4/5 rounded bg-slate-800" />
            </Card>
          ))}
        </div>
      </div>
    );
  }

  if (jobs.length === 0 && !isLoading) {
    return (
      <div>
        <PageHeader
          title="Job Discovery"
          subtitle="No personalized job recommendations available"
        />
        {error && (
          <Card className="mb-6 border-rose-500/40 bg-rose-500/10">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <p role="alert" className="text-sm text-rose-300">
                {error}
              </p>
              <button
                onClick={() => setCurrentIndex(0)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/40 px-3 py-1.5 text-xs font-medium text-rose-200 hover:bg-rose-500/20"
              >
                <RefreshCw className="h-3.5 w-3.5" /> Retry
              </button>
            </div>
          </Card>
        )}
        {!error && (
          <Card className="py-12 text-center">
            <Briefcase className="mx-auto mb-3 h-8 w-8 text-slate-500" />
            <h2 className="text-base font-semibold text-white">
              No jobs matched your profile
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              Try updating your profile or resume to get more personalized recommendations.
            </p>
          </Card>
        )}
      </div>
    );
  }

  return (
    <div>
      <PageHeader
        title="Job Discovery"
        subtitle="Swipe right to show interest, left to pass on jobs"
      />

      <div className="min-h-[500px]">
        {jobs.length > 0 && currentIndex < jobs.length ? (
          <renderJobCard job={jobs[currentIndex]} index={currentIndex} />
        ) : (
          <Card className="py-12 text-center">
            <Briefcase className="mx-auto mb-3 h-8 w-8 text-slate-500" />
            <h2 className="text-base font-semibold text-white">
              No more jobs to show
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              All recommended jobs have been swiped. Check back later for new listings.
            </p>
          </Card>
        )}
      </div>

      {/* Stats bar */}
      {jobs.length > 0 && (
        <div className="mt-4 grid grid-cols-3 gap-4">
          <div>
            <p className="text-xs text-slate-400">Likes</p>
            <p className="text-2xl font-bold text-indigo-400">{likeCount}</p>
          </div>
          <div>
            <p className="text-xs text-slate-400">Passes</p>
            <p className="text-2xl font-bold text-slate-400">{passCount}</p>
          </div>
          <div>
            <p className="text-xs text-slate-400">Swiped</p>
            <p className="text-2xl font-bold text-indigo-400">
              {likeCount + passCount}
            </p>
          </div>
        </div>
      )}

      {/* Filters section - use same discover filters */}
      <Card className="mt-6">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            // Apply filters and reload recommended jobs
          }}
          className="mb-4 flex flex-col gap-3 sm:flex-row"
        >
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500"
            />
            <input
              type="text"
              aria-label="Search jobs"
              value=""
              onChange={(e) => {}}
              placeholder="Search by title, company, or keyword..."
              className="w-full rounded-xl border border-slate-700 bg-slate-950 py-2.5 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
            <select
              aria-label="Location filter"
              className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-indigo-500 focus:outline-none"
            >
              <option value="">All Locations</option>
              {filterOptions.locations.map((loc) => (
                <option key={loc} value={loc}>
                  {loc}
                </option>
              ))}
            </select>

            <select
              aria-label="Employment type filter"
              className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-indigo-500 focus:outline-none"
            >
              <option value="">All Types</option>
              {filterOptions.job_types.map((jt) => (
                <option key={jt} value={jt}>
                  {formatLabel(jt)}
                </option>
              ))}
            </select>

            <select
              aria-label="Work mode filter"
              className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-indigo-500 focus:outline-none"
            >
              <option value="">All Work Modes</option>
              {filterOptions.work_modes.map((wm) => (
                <option key={wm} value={wm}>
                  {formatLabel(wm)}
                </option>
              ))}
            </select>

            <select
              aria-label="Experience level filter"
              className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-indigo-500 focus:outline-none"
            >
              <option value="">All Experience</option>
              {filterOptions.experience_levels.map((el) => (
                <option key={el} value={el}>
                  {formatLabel(el)}
                </option>
              ))}
            </select>

            <select
              aria-label="Skill filter"
              className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-indigo-500 focus:outline-none"
            >
              <option value="">All Skills</option>
              {filterOptions.skills.map((sk) => (
                <option key={sk} value={sk}>
                  {sk}
                </option>
              ))}
            </select>

            <select
              aria-label="Sort jobs"
              className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-indigo-500 focus:outline-none"
            >
              <option value="relevance">Sort: Relevance</option>
              <option value="newest">Sort: Newest</option>
            </select>
          </div>
        </form>
      </Card>
    </div>
  );
}