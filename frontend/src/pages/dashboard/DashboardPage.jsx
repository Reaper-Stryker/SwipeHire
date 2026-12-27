import { motion } from 'framer-motion';
import { Flame, FileText, KanbanSquare, Sparkles } from 'lucide-react';
import { Link } from 'react-router-dom';
import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';
import { useApiHealth } from '../../hooks/useApiHealth';
import { ROUTES } from '../../utils/constants';

const quickModules = [
  {
    title: 'Discover Jobs',
    description: 'Tinder-style swipe deck for AI-matched jobs and internships.',
    to: ROUTES.DISCOVER,
    icon: Flame,
    branch: 'feature/frontend',
  },
  {
    title: 'Profile & Resume',
    description: 'Upload your PDF resume and manage target skills & preferences.',
    to: ROUTES.PROFILE,
    icon: FileText,
    branch: 'feature/ai-matching',
  },
  {
    title: 'Application Tracker',
    description: 'Track saved, applied, interviewing, and rejected opportunities.',
    to: ROUTES.TRACKER,
    icon: KanbanSquare,
    branch: 'feature/tracker',
  },
];

export default function DashboardPage() {
  const { status, databaseConfigured } = useApiHealth();

  return (
    <div>
      <PageHeader
        title="SwipeHire Dashboard"
        subtitle="AI-powered job and internship discovery workspace."
        badge={<Badge variant="indigo">Initial Skeleton</Badge>}
      />

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
      >
        <Card className="mb-6 bg-gradient-to-br from-indigo-950/60 via-slate-900 to-slate-900">
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <div className="mb-2 inline-flex items-center gap-2 rounded-full bg-indigo-500/10 px-3 py-1 text-xs font-medium text-indigo-300">
                <Sparkles className="h-3.5 w-3.5" />
                Project Foundation Ready
              </div>
              <h2 className="text-xl font-semibold text-white">
                Swipe right on roles that match your resume.
              </h2>
              <p className="mt-1 max-w-xl text-sm text-slate-400">
                All modules are scaffolded cleanly so the 6-developer team can
                build frontend, backend, database, job aggregation, AI matching,
                and tracking independently.
              </p>
            </div>
            <div className="flex flex-col gap-2 text-xs text-slate-300">
              <div className="rounded-xl border border-slate-700/80 bg-slate-950/60 px-4 py-2.5">
                Backend API:{' '}
                <span className="font-semibold text-white uppercase">
                  {status}
                </span>
              </div>
              <div className="rounded-xl border border-slate-700/80 bg-slate-950/60 px-4 py-2.5">
                Database:{' '}
                <span className="font-semibold text-white">
                  {databaseConfigured ? 'Configured' : 'Not configured yet'}
                </span>
              </div>
            </div>
          </div>
        </Card>

        <div className="grid gap-4 md:grid-cols-3">
          {quickModules.map(({ title, description, to, icon: Icon, branch }) => (
            <Link key={to} to={to} className="group block">
              <Card className="h-full transition group-hover:border-indigo-500/50">
                <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500/10 text-indigo-400">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-semibold text-white">{title}</h3>
                <p className="mt-1.5 text-sm text-slate-400">{description}</p>
                <div className="mt-4">
                  <Badge>{branch}</Badge>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      </motion.div>
    </div>
  );
}
