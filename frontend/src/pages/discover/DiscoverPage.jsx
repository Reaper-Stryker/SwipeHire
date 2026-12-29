import { useCallback, useEffect, useRef, useState } from 'react';
import {
  Briefcase,
  Building2,
  ChevronLeft,
  ChevronRight,
  ExternalLink,
  MapPin,
  RefreshCw,
  Search,
  SlidersHorizontal,
} from 'lucide-react';
import PageHeader from '../../components/common/PageHeader';
import Badge from '../../components/ui/Badge';
import Card from '../../components/ui/Card';
import { applicationsService, jobsService } from '../../services/api';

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

export default function DiscoverPage() {
  const [jobs, setJobs] = useState([]);
  const [filterOptions, setFilterOptions] = useState(EMPTY_FILTERS);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [location, setLocation] = useState('');
  const [jobType, setJobType] = useState('');
  const [workMode, setWorkMode] = useState('');
  const [experienceLevel, setExperienceLevel] = useState('');
  const [skill, setSkill] = useState('');
  const [sort, setSort] = useState('newest');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [savedJobIds, setSavedJobIds] = useState([]);
  const [saveError, setSaveError] = useState('');

  const jobsRequestIdRef = useRef(0);
  const jobsAbortControllerRef = useRef(null);

  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    jobsService
      .getFilters({ signal: controller.signal })
      .then((res) => {
        if (!active || controller.signal.aborted) return;
        const data = res.data?.data;
        if (data) {
          setFilterOptions({
            locations: data.locations || [],
            job_types: data.job_types || [],
            work_modes: data.work_modes || [],
            experience_levels: data.experience_levels || [],
            skills: data.skills || [],
          });
        }
      })
      .catch(() => {
        // Non-blocking: job list request will surface connectivity errors
      });

    return () => {
      active = false;
      controller.abort();
    };
  }, []);

  const isRequestCanceled = (err) =>
    err?.name === 'AbortError' ||
    err?.name === 'CanceledError' ||
    err?.code === 'ERR_CANCELED';

  const fetchJobs = useCallback(async () => {
    if (jobsAbortControllerRef.current) {
      jobsAbortControllerRef.current.abort();
    }
    const controller = new AbortController();
    jobsAbortControllerRef.current = controller;
    const requestId = ++jobsRequestIdRef.current;

    setIsLoading(true);
    setError('');
    try {
      const params = {
        sort,
        page,
        limit: 9,
      };
      if (search) params.search = search;
      if (location) params.location = location;
      if (jobType) params.job_type = jobType;
      if (workMode) params.work_mode = workMode;
      if (experienceLevel) params.experience_level = experienceLevel;
      if (skill) params.skill = skill;

      const res = await jobsService.list(params, { signal: controller.signal });
      if (controller.signal.aborted || requestId !== jobsRequestIdRef.current) {
        return;
      }
      const data = res.data?.data;
      setJobs(data?.items || []);
      setTotal(data?.total ?? 0);
      setTotalPages(data?.total_pages ?? 1);
    } catch (err) {
      if (
        controller.signal.aborted ||
        requestId !== jobsRequestIdRef.current ||
        isRequestCanceled(err)
      ) {
        return;
      }
      setError(
        err.response?.data?.message ||
          'Unable to load jobs right now. Please try again.'
      );
      setJobs([]);
    } finally {
      if (requestId === jobsRequestIdRef.current && !controller.signal.aborted) {
        setIsLoading(false);
      }
    }
  }, [search, location, jobType, workMode, experienceLevel, skill, sort, page]);

  useEffect(() => {
    fetchJobs();
    return () => {
      if (jobsAbortControllerRef.current) {
        jobsAbortControllerRef.current.abort();
      }
    };
  }, [fetchJobs]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    setSearch(searchInput.trim());
  };

  const handleFilterChange = (setter) => (e) => {
    setPage(1);
    setter(e.target.value);
  };

  const clearFilters = () => {
    setSearchInput('');
    setSearch('');
    setLocation('');
    setJobType('');
    setWorkMode('');
    setExperienceLevel('');
    setSkill('');
    setSort('newest');
    setPage(1);
  };

  const saveJob = async (jobId) => {
    setSaveError('');
    try {
      await applicationsService.create({ job_id: jobId, status: 'saved' });
      setSavedJobIds((ids) => [...new Set([...ids, jobId])]);
    } catch (err) {
      setSaveError(err.response?.data?.message || err.response?.data?.detail || 'Could not save this job.');
    }
  };

  const hasActiveFilters = Boolean(
    search || location || jobType || workMode || experienceLevel || skill
  );

  return (
    <div>
      <PageHeader
        title="Discover Jobs"
        subtitle="Browse active jobs and internships aggregated from permitted sources."
        badge={<Badge variant="indigo">{total} Active</Badge>}
      />

      {/* Search & Filters */}
      {saveError && <p role="alert" className="mb-4 text-sm text-rose-300">{saveError}</p>}
      <Card className="mb-6">
        <form onSubmit={handleSearchSubmit} className="mb-4 flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
            <input
              type="text"
              aria-label="Search jobs"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder="Search by title, company, or keyword..."
              className="w-full rounded-xl border border-slate-700 bg-slate-950 py-2.5 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
            />
          </div>
          <button
            type="submit"
            className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-500"
          >
            Search
          </button>
        </form>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <select
            aria-label="Location filter"
            value={location}
            onChange={handleFilterChange(setLocation)}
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
            value={jobType}
            onChange={handleFilterChange(setJobType)}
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
            value={workMode}
            onChange={handleFilterChange(setWorkMode)}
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
            value={experienceLevel}
            onChange={handleFilterChange(setExperienceLevel)}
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
            value={skill}
            onChange={handleFilterChange(setSkill)}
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
            value={sort}
            onChange={handleFilterChange(setSort)}
            className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-200 focus:border-indigo-500 focus:outline-none"
          >
            <option value="newest">Sort: Newest</option>
            <option value="oldest">Sort: Oldest</option>
            <option value="title">Sort: Title A–Z</option>
            <option value="company">Sort: Company A–Z</option>
          </select>
        </div>

        {hasActiveFilters && (
          <div className="mt-3 flex items-center justify-between text-xs text-slate-400">
            <span className="inline-flex items-center gap-1.5">
              <SlidersHorizontal className="h-3.5 w-3.5" />
              Filters active
            </span>
            <button
              type="button"
              onClick={clearFilters}
              className="text-indigo-400 hover:underline"
            >
              Clear filters
            </button>
          </div>
        )}
      </Card>

      {/* Error state */}
      {error && (
        <Card className="mb-6 border-rose-500/40 bg-rose-500/10">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p role="alert" className="text-sm text-rose-300">
              {error}
            </p>
            <button
              type="button"
              onClick={fetchJobs}
              className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/40 px-3 py-1.5 text-xs font-medium text-rose-200 hover:bg-rose-500/20"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Retry
            </button>
          </div>
        </Card>
      )}

      {/* Loading state */}
      {isLoading ? (
        <div
          role="status"
          aria-live="polite"
          className="grid gap-4 md:grid-cols-2 lg:grid-cols-3"
        >
          {[1, 2, 3].map((n) => (
            <Card key={n} className="animate-pulse">
              <div className="mb-3 h-5 w-2/3 rounded bg-slate-800" />
              <div className="mb-4 h-3.5 w-1/3 rounded bg-slate-800" />
              <div className="mb-2 h-3 w-full rounded bg-slate-800" />
              <div className="h-3 w-4/5 rounded bg-slate-800" />
            </Card>
          ))}
          <span className="sr-only">Loading jobs...</span>
        </div>
      ) : jobs.length === 0 ? (
        !error && (
          <Card className="py-12 text-center">
            <Briefcase className="mx-auto mb-3 h-8 w-8 text-slate-500" />
            <h2 className="text-base font-semibold text-white">No jobs found</h2>
            <p className="mt-1 text-sm text-slate-400">
              {hasActiveFilters
                ? 'Try adjusting or clearing your search filters.'
                : 'No active listings are available yet.'}
            </p>
          </Card>
        )
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {jobs.map((job) => (
              <Card
                key={job.id}
                className="flex flex-col justify-between transition hover:border-indigo-500/40"
              >
                <div>
                  <div className="mb-3 flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <h2 className="text-base font-semibold text-white">
                        {job.title}
                      </h2>
                      <p className="mt-0.5 flex items-center gap-1.5 text-xs text-slate-400">
                        <Building2 className="h-3.5 w-3.5 shrink-0" />
                        {job.company}
                      </p>
                    </div>
                    {job.work_mode && (
                      <Badge variant="indigo">{formatLabel(job.work_mode)}</Badge>
                    )}
                  </div>

                  <div className="mb-3 flex flex-wrap gap-2 text-xs text-slate-400">
                    {job.location && (
                      <span className="inline-flex items-center gap-1">
                        <MapPin className="h-3.5 w-3.5" />
                        {job.location}
                      </span>
                    )}
                    {job.job_type && (
                      <span className="inline-flex items-center gap-1">
                        <Briefcase className="h-3.5 w-3.5" />
                        {formatLabel(job.job_type)}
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
                </div>

                <div className="mt-auto border-t border-slate-800 pt-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="truncate text-[11px] text-slate-500">
                      Source: {job.source_name || 'Unknown'}
                    </span>
                    <a
                      href={job.apply_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-indigo-600/20 px-3 py-1.5 text-xs font-medium text-indigo-300 transition hover:bg-indigo-600 hover:text-white"
                    >
                      Apply
                      <ExternalLink className="h-3 w-3" />
                    </a>
                    <button
                      type="button"
                      disabled={savedJobIds.includes(job.id)}
                      onClick={() => saveJob(job.id)}
                      className="inline-flex shrink-0 items-center rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 disabled:cursor-default disabled:opacity-60"
                    >
                      {savedJobIds.includes(job.id) ? 'Saved' : 'Save'}
                    </button>
                  </div>
                </div>
              </Card>
            ))}
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="mt-6 flex items-center justify-between">
              <p className="text-xs text-slate-400">
                Page {page} of {totalPages} ({total} total)
              </p>
              <div className="flex gap-2">
                <button
                  type="button"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  <ChevronLeft className="h-3.5 w-3.5" />
                  Previous
                </button>
                <button
                  type="button"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  Next
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
