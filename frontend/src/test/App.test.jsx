import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import Badge from '../components/ui/Badge';
import Card from '../components/ui/Card';
import PageHeader from '../components/common/PageHeader';
import { AuthProvider } from '../context/AuthContext';
import AppRoutes from '../routes/AppRoutes';

vi.mock('../services/api', () => ({
  TOKEN_STORAGE_KEY: 'swipehire_token',
  setUnauthorizedHandler: vi.fn(),
  default: { get: vi.fn() },
  healthService: {
    check: vi.fn(() =>
      Promise.resolve({
        data: { data: { status: 'ok', database_configured: false } },
      })
    ),
  },
  authService: {
    me: vi.fn(() =>
      Promise.resolve({
        data: {
          data: {
            id: 'user-1',
            full_name: 'Alex Rivera',
            email: 'alex@example.com',
            profile: {},
          },
        },
      })
    ),
    updateMe: vi.fn(),
    login: vi.fn(),
    register: vi.fn(),
  },
  resumeService: {
    getMe: vi.fn(() => Promise.reject({ response: { status: 404 } })),
    getParsed: vi.fn(() => Promise.reject({ response: { status: 404 } })),
    upload: vi.fn(),
    deleteMe: vi.fn(),
  },
  jobsService: {
    list: vi.fn(() =>
      Promise.resolve({
        data: { data: { items: [], page: 1, limit: 9, total: 0, total_pages: 1 } },
      })
    ),
    getFilters: vi.fn(() => Promise.resolve({ data: { data: {} } })),
    getById: vi.fn(),
    getSources: vi.fn(),
  },
  applicationsService: {
    list: vi.fn(() => Promise.resolve({ data: { data: { items: [], status_counts: {}, total: 0 } } })),
    create: vi.fn(),
    update: vi.fn(),
  },
  matchingService: { recommended: vi.fn() },
  swipeService: { record: vi.fn(), undo: vi.fn(), getSummary: vi.fn(), list: vi.fn() },
}));

describe('UI Components', () => {
  it('renders Badge text', () => {
    render(<Badge variant="success">API: Online</Badge>);
    expect(screen.getByText('API: Online')).toBeInTheDocument();
  });

  it('renders Card content', () => {
    render(<Card>Card Content</Card>);
    expect(screen.getByText('Card Content')).toBeInTheDocument();
  });

  it('renders PageHeader title and subtitle', () => {
    render(<PageHeader title="Test Title" subtitle="Test Subtitle" />);
    expect(screen.getByText('Test Title')).toBeInTheDocument();
    expect(screen.getByText('Test Subtitle')).toBeInTheDocument();
  });
});

describe('App Routing', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  const renderRoute = (initialEntry) =>
    render(
      <MemoryRouter initialEntries={[initialEntry]}>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </MemoryRouter>
    );

  it('redirects unauthenticated users from protected routes to /login', async () => {
    renderRoute('/dashboard');
    expect(await screen.findByText('Welcome back')).toBeInTheDocument();
  });

  it('renders Login page on /login', () => {
    renderRoute('/login');
    expect(screen.getByText('Welcome back')).toBeInTheDocument();
  });

  it('renders Register page on /register', () => {
    renderRoute('/register');
    expect(screen.getByText('Create account')).toBeInTheDocument();
  });

  it('renders Dashboard on /dashboard when authenticated', async () => {
    localStorage.setItem('swipehire_token', 'valid-test-token');
    renderRoute('/dashboard');
    expect(await screen.findByText('SwipeHire Dashboard')).toBeInTheDocument();
  });

  it('renders Discover Jobs on /discover when authenticated', async () => {
    localStorage.setItem('swipehire_token', 'valid-test-token');
    renderRoute('/discover');
    expect(
      await screen.findByRole('heading', { name: 'Discover Jobs' })
    ).toBeInTheDocument();
  });

  it('renders Profile page on /profile when authenticated', async () => {
    localStorage.setItem('swipehire_token', 'valid-test-token');
    renderRoute('/profile');
    expect(await screen.findByText('User Profile & Resume')).toBeInTheDocument();
  });

  it('renders Application Tracker on /tracker when authenticated', async () => {
    localStorage.setItem('swipehire_token', 'valid-test-token');
    renderRoute('/tracker');
    expect(
      await screen.findByRole('heading', { name: 'Application Tracker' })
    ).toBeInTheDocument();
  });
});
