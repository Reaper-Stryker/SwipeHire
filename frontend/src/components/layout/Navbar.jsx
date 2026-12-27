import { Menu, Sparkles } from 'lucide-react';
import { Link } from 'react-router-dom';
import { APP_NAME, ROUTES } from '../../utils/constants';
import { useApiHealth } from '../../hooks/useApiHealth';
import Badge from '../ui/Badge';

export default function Navbar({ onMenuClick }) {
  const { status } = useApiHealth();

  const statusBadge = {
    checking: <Badge variant="default">API: Checking...</Badge>,
    online: <Badge variant="success">API: Online</Badge>,
    offline: <Badge variant="warning">API: Offline</Badge>,
  }[status];

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-800 bg-slate-950/90 px-4 backdrop-blur lg:px-6">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onMenuClick}
          className="rounded-lg p-2 text-slate-400 hover:bg-slate-800 hover:text-white lg:hidden"
          aria-label="Toggle sidebar"
        >
          <Menu className="h-5 w-5" />
        </button>
        <Link
          to={ROUTES.DASHBOARD}
          className="flex items-center gap-2 font-semibold text-white"
        >
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-indigo-500 to-fuchsia-500">
            <Sparkles className="h-4 w-4 text-white" />
          </span>
          <span className="tracking-tight">{APP_NAME}</span>
        </Link>
      </div>

      <div className="flex items-center gap-3">
        {statusBadge}
        <Link
          to={ROUTES.LOGIN}
          className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500 hover:text-white"
        >
          Sign In
        </Link>
      </div>
    </header>
  );
}
