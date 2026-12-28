"""Create RecommendedJobs frontend component."""
import os

# Create RecommendedJobs page
page_path = r"d:\Projects\Mini-Project\frontend\src\pages\recommended_jobs.py"
content = r'''import { useEffect, useState } from 'react';
import { 
  Search, 
  Filter, 
  MapPin, 
  Loader2, 
  X,
  ArrowLeft,
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  Settings,
  Info,
} from 'lucide-react';
import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';
import { api } from '../../services/api';
import { useForm } from 'react-hook-form';
import { useSearchParams, useNavigate } from 'react-router-dom';

const EMPTY_FILTERS = {
  locations: [],
  jobTypes: [],
  workModes: [],
  experienceLevels: [],
  skills: [],
};

export default function RecommendedJobsPage() {
  const [jobs, setJobs] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [filterOptions, setFilterOptions] = useState(EMPTY_FILTERS);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [matchFilter, setMatchFilter] = useState('all'); // excellent, good, fair, poor
  const navigate = useNavigate();

  // Get search params from URL
  const { data: params, error: paramError } = useSearchParams();
  const search = params?.get('search') || '';
  const loc = params?.get('location') || '';
  const jt = params?.get('jobType') || '';
  const wm = params?.get('workMode') || '';
  const el = params?.get('experienceLevel') || '';
  const mf = params?.get('matchFilter') || 'all';

  // Initialize filters from URL params and fetch data
  useEffect(() => {
    // Parse filter options from URL params if needed
    // For now, fetch with basic params
    fetchRecommendedJobs();
  }, [search, loc, jt, wm, el]);

  const fetchRecommendedJobs = async () => {
    setIsLoading(true);
    setError('');
    try {
      const res = await api.get('/api/v1/jobs/recommended', {
        params: {
          search,
          location: loc,
          jobType: jt,
          workMode: wm,
          experienceLevel: el,
          page,
          limit: 10,
        },
      });
      const data = res.data?.data;
      setJobs(data?.items || []);
      setTotal(data?.total ?? 0);
      setTotalPages(data?.total_pages ?? 1);
    } catch (err) {
      setError(
        err.response?.data?.message ||
        'Unable to load recommended jobs. Please try again.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    setPage(1);
    await fetchRecommendedJobs();
  };

  const handleFilterChange = async (e) => {
    setPage(1);
    // Update URL params logic would go here
    await fetchRecommendedJobs();
  };

  const clearFilters = async () => {
    setPage(1);
    // Clear URL params
    await fetchRecommendedJobs();
  };

  // Compute if there are active filters
  const hasActiveFilters = Boolean(
    search || loc || jt || wm || el || filterOptions.skills.length > 0
  );

  // Filter jobs by match category if specified
  const filteredJobs = matchFilter !== 'all'
    ? jobs.filter(j => j.match_category === matchFilter)
    : jobs;

  const pageJobs = filteredJobs.slice(
    (page - 1) * 10,
    page * 10
  );

  return (
    <div>
      <PageHeader
        title="Recommended Jobs"
        subtitle="Jobs matched to your profile and resume"
        badge={<Badge variant="indigo">87% Match</Badge>}
      />

      {/* Search & Filters Card */}
      <Card className="mb-6">
        <form onSubmit={handleSearch} className="mb-4 flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
            <input
              type="text"
              aria-label="Search jobs"
              value={search}
              onChange={(e) => /* setSearch */}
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

        {hasActiveFilters && (
          <div className="mt-3 flex items-center justify-between text-xs text-slate-400">
            <span>Filters active</button>
            <button onClick={clearFilters} className="text-indigo-400 hover:underline">
              Clear filters
            </button>
          </div>
        )}

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <select
            aria-label="Location filter"
            className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Locations</option>
            <option value="Remote">Remote</option>
            <option value="Boston">Boston</option>
            <option value="New York">New York</option>
            {/* Dynamic filter options would come from API */}
          </select>

          <select
            aria-label="Job type filter"
            className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Types</option>
            <option value="full_time">Full Time</option>
            <option value="part_time">Part Time</option>
            <option value="internship">Internship</option>
          </select>

          <select
            aria-label="Work mode filter"
            className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Work Modes</option>
            <option value="remote">Remote</option>
            <option value="hybrid">Hybrid</option>
            <option value="onsite">Onsite</option>
          </select>

          <select
            aria-label="Experience level filter"
            className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-indigo-500 focus:outline-none"
          >
            <option value="">All Experience</option>
            <option value="internship">Internship</option>
            <option value="entry_level">Entry Level</option>
            <option value="junior">Junior</option>
            <option value="mid">Mid-Level</option>
            <option value="senior">Senior</option>
          </select>

          <select
            aria-label="Match filter"
            className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-indigo-500 focus:outline-none"
          >
            <option value="all">All Matches</option>
            <option value="excellent">Excellent Match (80%+)</option>
            <option value="good">Good Match (60-79%)</option>
            <option value="fair">Fair Match (40-59%)</option>
            <option value="poor">Poor Match (<40%)</option>
          </select>
        </div>
      </Card>

      {/* Jobs List */}
      {isLoading ? (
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
      ) : jobs.length === 0 ? (
        !error && (
          <Card className="py-12 text-center">
            <Briefcase className="mx-auto mb-3 h-8 w-8 text-slate-500" />
            <h2 className="text-base font-semibold text-white">No jobs found</h2>
            <p className="mt-1 text-sm text-slate-400">
              {hasActiveFilters
                ? 'Try adjusting or clearing your search filters.'
                : 'No active listings match your criteria. Your resume and profile will be used to match future listings.'}
            </p>
          </Card>
        )
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {pageJobs.map((job) => (
            <Card
              key={job.id}
              className="flex flex-col justify-between transition hover:border-indigo-500/40"
            >
              <div className="p-4 flex flex-col gap-2">
                <h2 className="text-base font-semibold text-white">
                  {job.title}
                </h2>
                <p className="text-xs text-slate-400">
                  {job.company}
                </p>
                <div className="flex items-center gap-2 text-xs text-slate-400">
                  <MapPin className="h-3.5 w-3.5 shrink-0" /> {job.location}
                  {job.work_mode && (
                    <Badge variant="indigo" className="ml-1">
                      {job.work_mode}
                    </Badge>
                  )}
                </div>
                <p className="text-[11px] text-slate-300 line-clamp-2">
                  {job.description || 'No description available'}
                </p>

                {/* Match Score */}
                <div className="mt-3 p-3 rounded-xl bg-indigo-500/20">
                  <div className="flex items-center gap-2">
                    <Badge
                      variant={job.match_category.toLowerCase().replace(' ', '-').replace('/', '-') as 'default' | 'primary' | 'success' | 'destructive'}
                      className="h-5 w-5"
                    >
                      {Math.round(job.match_score)}%
                    </Badge>
                    <span className="text-white font-medium">{job.match_category}</span>
                  </div>
                  <div className="mt-1 text-xs">
                    <span className="text-indigo-300">Matched: {job.breakdown?.skills?.matched?.join(' · ') || 'N/A'}</span>
                    {job.breakdown?.skills?.missing?.length > 0 && (
                      <span className="text-slate-400 ml-2">Missing: {job.breakdown?.skills?.missing?.join(' · ') || ''}</span>
                    )}
                  </div>
                </div>

                {/* Match Reasons */}
                {job.reasons && job.reasons.length > 0 && (
                  <p className="mt-2 text-xs text-slate-300 line-clamp-2">
                    {job.reasons.slice(0, 3).join('. ')}.
                  </p>
                )}

                <div className="mt-3 border-t border-slate-800 pt-3">
                  <div className="flex items-center justify-between text-xs text-slate-500">
                    <span>Source: {job.source_name || 'Unknown'}</span>
                    <a
                      href={job.apply_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-indigo-400 hover:underline text-xs font-medium"
                    >
                      Apply
                      <ExternalLink className="h-3 w-3 ml-1" />
                    </a>
                  </div>
                </div>
              </div>

              <div className="p-3 border-t border-slate-800">
                <Details>
                  <Summary>Match Details</Summary>
                  <div className="space-y-2 text-xs text-slate-300">
                    <div>
                      <strong>Matched Skills:</strong> {job.breakdown?.skills?.matched?.join(', ') || 'N/A'}
                    </div>
                    <div>
                      <strong>Missing Skills:</strong> {job.breakdown?.skills?.missing?.join(', ') || 'N/A'}
                    </div>
                    <div>
                      <strong>Experience:</strong> {job.breakdown?.experience?.score ? 
                        `${job.breakdown.experience.score}/20 pts` : 'N/A'}
                    </div>
                    <div>
                      <strong>Role Match:</strong> {job.breakdown?.role?.matched ? 'Yes' : 'Partial'}
                    </div>
                    <div>
                      <strong>Location:</strong> {job.breakdown?.location?.score ? 
                        `${job.breakdown.location.score}/10 pts` : 'N/A'}
                    </div>
                  </div>
                </Details>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="mt-6 flex items-center justify-between">
          <p className="text-xs text-slate-400">
            Page {page} of {totalPages} ({total} total)
          </p>
          <div className="flex gap-2">
            <button
              disabled={page <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition:hover:border-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              <ChevronLeft className="h-3.5 w-3.5" /> Previous
            </button>
            <button
              disabled={page >= totalPages}
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition:hover:border-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Next
              <ChevronRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
'''

with open(r"d:\Projects\Mini-Project\frontend\src\pages\recommended_jobs.py", 'w') as f:
    f.write(content)
print(f"Created RecommendedJobs page at {page_path}")
