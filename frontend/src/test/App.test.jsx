import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import Badge from '../components/ui/Badge';
import Card from '../components/ui/Card';
import PageHeader from '../components/common/PageHeader';
import { AuthProvider } from '../context/AuthContext';
import AppRoutes from '../routes/AppRoutes';

// Avoid real network calls during unit tests
vi.mock('../services/api', () => ({
  default: { get: vi.fn() },
  healthService: {
    check: vi.fn(() =>
      Promise.resolve({
        data: { data: { status: 'ok', database_configured: false } },
      })
    ),
  },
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
  const renderRoute = (initialEntry) =>
    render(
      <MemoryRouter initialEntries={[initialEntry]}>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </MemoryRouter>
    );

  it('renders Dashboard on /dashboard', async () => {
    renderRoute('/dashboard');
    expect(await screen.findByText('SwipeHire Dashboard')).toBeInTheDocument();
  });

  it('renders Discover Jobs on /discover', async () => {
    renderRoute('/discover');
    expect(
      await screen.findByRole('heading', { name: 'Discover Jobs' })
    ).toBeInTheDocument();
  });

  it('renders Login page on /login', () => {
    renderRoute('/login');
    expect(screen.getByText('Welcome back')).toBeInTheDocument();
  });

  it('renders Register page on /register', () => {
    renderRoute('/register');
    expect(screen.getByText('Create account')).toBeInTheDocument();
  });

  it('renders Profile page on /profile', async () => {
    renderRoute('/profile');
    expect(await screen.findByText('User Profile & Resume')).toBeInTheDocument();
  });

  it('renders Application Tracker on /tracker', async () => {
    renderRoute('/tracker');
    expect(
      await screen.findByRole('heading', { name: 'Application Tracker' })
    ).toBeInTheDocument();
  });
});
