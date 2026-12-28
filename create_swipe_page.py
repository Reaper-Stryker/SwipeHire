"""Create SwipeJobs Tinder-style discovery page."""
import os

page_path = r"d:\Projects\Mini-Project\frontend\src\pages\swipe_jobs.py"
content = r'''import { useEffect, useState, useRef } from 'react';
import { 
  ArrowLeft,
  ArrowRight,
  Heart,
  Star,
  Loader2,
  XMark,
  Redo,
  Search,
  SlidersHorizontal,
  MapPin,
  HeartBroken,
} from 'lucide-react';
import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';
import { api } from '../../services/api';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { useDisclosure } from '@headlessui/react';

const JOB_CARD_ANIMATION_CLASS = 'swipe-card';

const EMPTY_STATE = {
  locations: [],
  jobTypes: [],
  workModes: [],
  experienceLevels: [],
  skills: [],
};

export default function SwipeJobsPage() {
  const [jobs, setJobs] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [swipeState, setSwipeState] = useState('ready'); // ready, swiping, undoing
  const [currentSwipe, setCurrentSwipe] = useState(null); // { jobId, action }
  const [canUndo, setCanUndo] = useState(false);
  const [swipeHistory, setSwipeHistory] = useState([]);
  const [matchFilter, setMatchFilter] = useState('all');
  const [showMatchDetails, setShowMatchDetails] = useState(false);
  const [selectedJobId, setSelectedJobId] = useState(null);

  const { data: params, error: paramError } = useSearchParams();
  const search = params?.get('search') || '';
  const loc = params?.get('location') || '';
  const jt = params?.get('jobType') || '';
  const wm = params?.get('workMode') || '';
  const el = params?.get('experienceLevel') || '';
  const mf = params?.get('matchFilter') || 'all';

  const navigate = useNavigate();

  // Initialize jobs from API
  useEffect(() => {
    fetchSwipeJobs();
  }, [search, loc, jt, wm, el, matchFilter]);

  const fetchSwipeJobs = async () => {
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
          matchFilter: matchFilter,
          page: 1,
          limit: 10,
        },
      });
      const data = res.data?.data;
      setJobs(data?.items || []);
      // Update swipe history from matched jobs
      // (would need separate swipe history API call)
    } catch (err) {
      setError(
        err.response?.data?.message ||
        'Unable to load jobs. Please try again.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  // Load swipe history
  useEffect(() => {
    loadSwipeHistory();
  }, []);

  const loadSwipeHistory = async () => {
    try {
      const res = await api.get('/api/v1/swipes');
      const data = res.data?.data;
      setSwipeHistory(data || []);
      // Update canUndo based on history
      setCanUndo(swipeHistory.length > 0);
    } catch (err) {
      // Silently fail - undo is bonus feature
    }
  };

  // Handle swipe actions
  const handleSwipe = async (jobId, action) => {
    setCurrentSwipe({ jobId, action });
    setSwipeState('swiping');
    
    try {
      await api.post('/api/v1/swipes', { job_id: jobId, action });
      
      // Update local state
      setSwipeState('ready');
      setCurrentSwipe(null);
      
      // Refresh jobs
      fetchSwipeJobs();
      
      // Update swipe history
      loadSwipeHistory();
      
      // Show feedback
      showSwipeFeedback(action);
      
    } catch (err) {
      setSwipeState('ready');
      setCurrentSwipe(null);
      setError(
        err.response?.data?.message ||
        'Unable to record swipe. Please try again.'
      );
    }
  };

  // Show feedback after swipe
  const showSwipeFeedback = (action) => {
    // Could show a toast or animation
    const duration = 2000;
    setTimeout(() => {
      setCurrentSwipe(null);
      setSwipeState('ready');
    }, duration);
  };

  // Undo last swipe
  const undoLastSwipe = async () => {
    if (!canUndo || !currentSwipe) return;
    
    setSwipeState('undoing');
    try {
      await api.post('/api/v1/swipes/undo', { job_id: currentSwipe.jobId });
      loadSwipeHistory();
      fetchSwipeJobs();
      setCanUndo(false);
      setSwipeState('ready');
    } catch (err) {
      setSwipeState('ready');
      setError('Unable to undo swipe. Please try again.');
    }
  };

  // Card drag handlers
  const cardRef = useRef(null);
  const [dragX, setDragX] = useState(0);
  const [isDragging, setIsDragging] = useState(false);

  const startDrag = (e) => {
    setIsDragging(true);
    setDragX(0);
  };

  const drag = (e) => {
    if (!isDragging) return;
    setDragX(e.clientX);
  };

  const endDrag = () => {
    if (!isDragging) return;
    setIsDragging(false);
    
    // Determine swipe direction
    const threshold = 50; // pixels
    const direction = dragX > threshold ? 'right' : (dragX < -threshold ? 'left' : 'none');
    
    if (direction !== 'none') {
      const job = jobs.find(j => j.id === selectedJobId);
      if (job) {
        handleSwipe(job.id, direction === 'right' ? 'like' : 'pass');
      }
    }
    
    setDragX(0);
  };

  // Keyboard shortcuts
  const handleKeyDown = (e) => {
    switch (e.key) {
      case 'ArrowRight':
        // Like
        if (selectedJobId) {
          const job = jobs.find(j => j.id === selectedJobId);
          if (job) handleSwipe(job.id, 'like');
        }
        break;
      case 'ArrowLeft':
        // Pass
        if (selectedJobId) {
          const job = jobs.find(j => j.id === selectedJobId);
          if (job) handleSwipe(job.id, 'pass');
        }
        break;
      case 'z':
        // Undo (with modifier)
        if (e.ctrlKey || e.metaKey) {
          e.preventDefault();
          undoLastSwipe();
        }
        break;
    }
  };

  // Card click handler for match details
  const handleJobClick = (jobId) => {
    setSelectedJobId(jobId);
    setShowMatchDetails(true);
  };

  // Close match details
  const closeMatchDetails = () => {
    setShowMatchDetails(false);
    setSelectedJobId(null);
  };

  // Compute filtered jobs
  const filteredJobs = matchFilter !== 'all'
    ? jobs.filter(j => j.match_category === matchFilter)
    : jobs;

  const pageJobs = filteredJobs.slice(0, 1); // Show one at a time for swipe

  // Compute if there are active filters
  const hasActiveFilters = Boolean(
    search || loc || jt || wm || el || matchFilter !== 'all'
  );

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 via-slate-950 to-slate-950 text-white">
      <PageHeader
        title="Discover Jobs"
        subtitle="Swipe right ❤️ to like, left ❌ to pass"
        badge={<Badge variant="indigo">Swipe Discovery</Badge>}
      />

      {/* Error state */}
      {error && (
        <Card className="mb-6 border-rose-500/40 bg-rose-500/10">
          <div className="flex flex-col items-center py-8">
            <XMark className="h-6 w-6 text-rose-400 mb-2 cursor-pointer" 
                   onClick={() => setError('')} />
            <p className="text-rose-300 text-sm">{error}</p>
            <button 
              onClick={() => {
                setError('');
                fetchSwipeJobs();
              }}
              className="mt-3 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500 transition"
            >
              Retry
            </button>
          </div>
        </Card>
      )}

      {/* Loading state */}
      {isLoading ? (
        <div className="min-h-60 flex items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
          <span className="ml-3 text-slate-400">Loading jobs...</span>
        </div>
      )}

      {/* No jobs state */}
      {jobs.length === 0 && !isLoading && !error && (
        <Card className="py-12 text-center">
          <HeartBroken className="mx-auto mb-3 h-12 w-12 text-slate-500" />
          <h2 className="text-base font-semibold text-white">No jobs found</h2>
          <p className="mt-2 text-slate-400">
            {hasActiveFilters
              ? 'Try adjusting your search filters.'
              : 'No active job listings are available. Upload your resume for personalized matching.'}
          </p>
          {swipeHistory.length > 0 && (
            <p className="mt-2 text-sm text-slate-400">
              You've {'liked' in swipeHistory ? 'liked' : 'passed on'} {swipeHistory.length} job{'s'.repeat(swipeHistory.length !== 1)}
            </p>
          )}
          <button
            onClick={() => navigate('/profile', { state: { from: 'swipe' } })}
            className="mt-4 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500 transition"
          >
            Add Resume for Better Matches
          </button>
        </Card>
      )}

      {/* Swipe cards */}
      {filteredJobs.length > 0 && !isLoading ? (
        <div className="grid gap-2 md:grid-cols-2 lg:grid-cols-3">
          {pageJobs.map((job) => (
            <SwipeJobCard
              key={job.id}
              job={job}
              onSwipe={handleSwipe}
              onUndo={undoLastSwipe}
              canUndo={canUndo}
              selectedJobId={selectedJobId}
              showMatchDetails={showMatchDetails}
              onCloseMatchDetails={closeMatchDetails}
              onJobClick={handleJobClick}
            />
          ))}
        </div>
      ) : (
        <p className="text-slate-400 text-center py-8">No more jobs in queue</p>
      )}

      {/* Match details modal */}
      {showMatchDetails && selectedJobId && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-zxl z-50 flex items-center justify-center p-4">
          <Card className="w-full max-w-3xl p-6">
            <h2 className="text-xl font-bold text-white mb-4">Match Details</h2>
            <button
              onClick={closeMatchDetails}
              className="absolute top-3 right-3 text-slate-400 hover:text-white transition"
            >
              <XMark className="h-5 w-5" />
            </button>
            <div className="space-y-4">
              {jobs.find(j => j.id === selectedJobId) && (
                <div>
                  <h3 className="text-lg font-bold text-white">{jobs.find(j => j.id === selectedJobId)?.title}</h3>
                  <p className="text-slate-400 mb-2">Company: {jobs.find(j => j.id === selectedJobId)?.company}</p>
                  <p className="text-slate-400 mb-2">Match: {jobs.find(j => j.id === selectedJobId)?.match_score}%</p>
                  <p className="text-slate-400 mb-2">Category: {jobs.find(j => j.id === selectedJobId)?.match_category}</p>
                  <p className="text-slate-400 mb-2">Source: {jobs.find(j => j.id === selectedJobId)?.source_name}</p>
                  <Details>
                    <Summary>Matched Skills</Summary>
                    <p>{jobs.find(j => j.id === selectedJobId)?.breakdown?.skills?.matched?.join(', ') || 'N/A'}</p>
                  </Details>
                  <Details>
                    <Summary>Missing Skills</Summary>
                    <p>{jobs.find(j => j.id === selectedJobId)?.breakdown?.skills?.missing?.join(', ') || 'N/A'}</p>
                  </Details>
                  <Details>
                    <Summary>Experience</Summary>
                    <p>{jobs.find(j => j.id === selectedJobId)?.breakdown?.experience?.score ? 
                      `${jobs.find(j => j.id === selectedJobId)?.breakdown.experience.score}/20 pts` : 'N/A'}</p>
                  </Details>
                  <Details>
                    <Summary>Role Match</Summary>
                    <p>{jobs.find(j => j.id === selectedJobId)?.breakdown?.role?.matched ? 'Matched' : 'Partial'}</p>
                  </Details>
                </div>
              )}
              <div className="mt-6">
                <button
                  onClick={closeMatchDetails}
                  className="w-full rounded-xl bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500 transition"
                >
                  Close
                </button>
              </div>
            </Card>
          </div>
        </div>
      )}

      {/* Undo banner */}
      {canUndo && currentSwipe && (
        <div className="fixed top-4 left-1/2 -translate-x-1/2 bg-slate-800/90 backdrop-blur-zxl px-4 py-3 rounded-xl z-50 animate-in fade-in-up-0 flex items-center gap-3">
          <Heart className="h-5 w-5 text-green-400" />
          <span className="text-slate-300">Undo {currentSwipe.action}?</button>
          <button
            onClick={undoLastSwipe}
            className="ml-3 rounded-xl bg-red-500 px-3 py-1 text-xs font-medium text-white hover:bg-red-600 transition"
          >
            Undo
          </button>
        </div>
      )}

      {/* Pagination/navigation */}
      {totalPages > 1 && (
        <div className="mt-6 flex items-center justify-between">
          <p className="text-slate-400">Page 1 of {totalPages}</p>
          <div className="flex gap-2">
            <button
              onClick={() => navigate('/swipe', { 
                search, loc, jt, wm, el, matchFilter: 'all' 
              })}
              className="rounded-lg border border-slate-600 px-3 py-1 text-sm text-slate-300 hover:bg-slate-200 transition"
            >
              All Jobs
            </button>
            <button
              disabled={canUndo}
              className="rounded-xl bg-indigo-600 px-3 py-1 text-sm font-medium text-white hover:bg-indigo-500 transition"
            >
              {canUndo ? 'Undo' : 'New Queue'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

/* Animations */
.swipe-card {
  animation: swipe-out var(--swipe-duration, 0.3s) var(--swipe-easing, cubic-bezier(0.4, 0, 0.2, 1));
}

@keyframes swipe-out {
  from {
    transform: translateX(0) translateY(0) scale(1);
    opacity: 1;
  }
  to {
    transform: translateX(var(--swipe-distance, 50px)) translateY(var(--swipe-distance, 50px)) scale(0.95);
    opacity: 0;
  }
}

/* Reduced motion preference */
@media (prefers-reduced-motion: reduce) {
  .swipe-card {
    animation: none !important;
    transition: none !important;
  }
}
'''

os.makedirs(os.path.dirname(page_path), exist_ok=True)
with open(page_path, 'w') as f:
    f.write(content)
print(f"Created SwipeJobs page at {page_path}")
