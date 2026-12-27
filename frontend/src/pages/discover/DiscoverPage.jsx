import { Briefcase, Heart, MapPin, X } from 'lucide-react';
import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';

export default function DiscoverPage() {
  return (
    <div>
      <PageHeader
        title="Discover Jobs"
        subtitle="Placeholder for the Tinder-style swipe deck powered by /api/v1/matching/recommendations."
        badge={<Badge variant="indigo">Placeholder</Badge>}
      />

      <div className="mx-auto max-w-md">
        <Card className="border-indigo-500/30 bg-slate-900">
          <div className="mb-4 flex items-start justify-between gap-3">
            <div>
              <h2 className="text-lg font-semibold text-white">
                Software Engineering Intern
              </h2>
              <p className="mt-0.5 text-sm text-slate-400">Sample Corp</p>
            </div>
            <Badge variant="success">88% Match</Badge>
          </div>

          <div className="mb-4 flex flex-wrap gap-3 text-xs text-slate-400">
            <span className="inline-flex items-center gap-1">
              <MapPin className="h-3.5 w-3.5" /> Remote
            </span>
            <span className="inline-flex items-center gap-1">
              <Briefcase className="h-3.5 w-3.5" /> Internship
            </span>
          </div>

          <p className="text-sm text-slate-300">
            This is a static placeholder card. Swipe gestures (Framer Motion)
            and real job recommendations will be connected in{' '}
            <code className="text-indigo-300">feature/frontend</code> and{' '}
            <code className="text-indigo-300">feature/ai-matching</code>.
          </p>

          <div className="mt-6 flex items-center justify-center gap-6">
            <button
              type="button"
              disabled
              className="flex h-12 w-12 items-center justify-center rounded-full border border-rose-500/40 bg-rose-500/10 text-rose-400 opacity-70"
              aria-label="Reject job (placeholder)"
            >
              <X className="h-5 w-5" />
            </button>
            <button
              type="button"
              disabled
              className="flex h-12 w-12 items-center justify-center rounded-full border border-emerald-500/40 bg-emerald-500/10 text-emerald-400 opacity-70"
              aria-label="Save job (placeholder)"
            >
              <Heart className="h-5 w-5" />
            </button>
          </div>
        </Card>
      </div>
    </div>
  );
}
