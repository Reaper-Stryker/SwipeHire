import {
  LayoutDashboard,
  Flame,
  Heart,
  KanbanSquare,
  User,
  LogIn,
  UserPlus,
  X,
} from 'lucide-react';
import { NavLink } from 'react-router-dom';
import { ROUTES, cn } from '../../utils/constants';

const primaryNav = [
  { to: ROUTES.DASHBOARD, label: 'Dashboard', icon: LayoutDashboard },
  { to: ROUTES.DISCOVER, label: 'Discover Jobs', icon: Flame },
  { to: ROUTES.SWIPE, label: 'Swipe Jobs', icon: Heart },
  { to: ROUTES.TRACKER, label: 'Application Tracker', icon: KanbanSquare },
  { to: ROUTES.PROFILE, label: 'Profile & Resume', icon: User },
];

const authNav = [
  { to: ROUTES.LOGIN, label: 'Login', icon: LogIn },
  { to: ROUTES.REGISTER, label: 'Register', icon: UserPlus },
];

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-800 bg-slate-950 p-4 transition-transform duration-200 lg:static lg:translate-x-0',
          open ? 'translate-x-0' : '-translate-x-full'
        )}
      >
        <div className="mb-4 flex items-center justify-between lg:hidden">
          <span className="text-sm font-semibold text-white">Navigation</span>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
            aria-label="Close sidebar"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <p className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Workspace
        </p>
        <nav className="space-y-1">
          {primaryNav.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition',
                  isActive
                    ? 'bg-indigo-600/20 text-indigo-300 border border-indigo-500/30'
                    : 'text-slate-400 hover:bg-slate-900 hover:text-white border border-transparent'
                )
              }
            >
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        <p className="mb-2 mt-8 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Auth (Preview)
        </p>
        <nav className="space-y-1">
          {authNav.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition',
                  isActive
                    ? 'bg-indigo-600/20 text-indigo-300 border border-indigo-500/30'
                    : 'text-slate-400 hover:bg-slate-900 hover:text-white border border-transparent'
                )
              }
            >
              <Icon className="h-4 w-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="mt-auto rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-xs text-slate-400">
          <p className="font-medium text-slate-200">Skeleton v0.1</p>
          <p className="mt-1">
            Starter shell ready for the 6-developer SwipeHire team.
          </p>
        </div>
      </aside>
    </>
  );
}
