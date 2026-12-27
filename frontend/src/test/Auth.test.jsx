import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { AuthProvider } from '../context/AuthContext';
import AppRoutes from '../routes/AppRoutes';
import { authService, TOKEN_STORAGE_KEY } from '../services/api';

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
    login: vi.fn(),
    register: vi.fn(),
    me: vi.fn(),
  },
}));

const renderAt = (path) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </MemoryRouter>
  );

describe('Authentication Flows', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
  });

  it('validates empty login form before calling API', async () => {
    renderAt('/login');
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));
    expect(
      await screen.findByText('Please enter both your email and password.')
    ).toBeInTheDocument();
    expect(authService.login).not.toHaveBeenCalled();
  });

  it('logs in successfully, stores token, and navigates to dashboard', async () => {
    authService.login.mockResolvedValueOnce({
      data: {
        data: {
          access_token: 'jwt-login-token',
          token_type: 'bearer',
          user: {
            id: 'u-1',
            full_name: 'Alex Rivera',
            email: 'alex@example.com',
          },
        },
      },
    });

    renderAt('/login');
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'alex@example.com' },
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'StrongPassword123!' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));

    expect(await screen.findByText('SwipeHire Dashboard')).toBeInTheDocument();
    expect(localStorage.getItem(TOKEN_STORAGE_KEY)).toBe('jwt-login-token');
  });

  it('shows API error message on failed login', async () => {
    authService.login.mockRejectedValueOnce({
      response: { data: { message: 'Invalid email or password.' } },
    });

    renderAt('/login');
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'alex@example.com' },
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'WrongPassword!' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Sign In' }));

    expect(
      await screen.findByText('Invalid email or password.')
    ).toBeInTheDocument();
    expect(localStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
  });

  it('validates short password during registration', async () => {
    renderAt('/register');
    fireEvent.change(screen.getByLabelText('Full Name'), {
      target: { value: 'Alex Rivera' },
    });
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'alex@example.com' },
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'short' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Create Account' }));

    expect(
      await screen.findByText('Password must be at least 8 characters long.')
    ).toBeInTheDocument();
    expect(authService.register).not.toHaveBeenCalled();
  });

  it('registers successfully and navigates to dashboard', async () => {
    authService.register.mockResolvedValueOnce({
      data: {
        data: {
          id: 'u-2',
          full_name: 'Maya Patel',
          email: 'maya@example.com',
          access_token: 'jwt-register-token',
          token_type: 'bearer',
        },
      },
    });

    renderAt('/register');
    fireEvent.change(screen.getByLabelText('Full Name'), {
      target: { value: 'Maya Patel' },
    });
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'maya@example.com' },
    });
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'StrongPassword123!' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Create Account' }));

    expect(await screen.findByText('SwipeHire Dashboard')).toBeInTheDocument();
    expect(localStorage.getItem(TOKEN_STORAGE_KEY)).toBe('jwt-register-token');
  });

  it('clears invalid stored token and redirects to login', async () => {
    localStorage.setItem(TOKEN_STORAGE_KEY, 'expired-or-invalid-token');
    authService.me.mockRejectedValueOnce({ response: { status: 401 } });

    renderAt('/dashboard');
    expect(await screen.findByText('Welcome back')).toBeInTheDocument();
    await waitFor(() => {
      expect(localStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
    });
  });

  it('logs out and redirects back to login', async () => {
    localStorage.setItem(TOKEN_STORAGE_KEY, 'valid-token');
    authService.me.mockResolvedValueOnce({
      data: {
        data: {
          id: 'u-1',
          full_name: 'Alex Rivera',
          email: 'alex@example.com',
        },
      },
    });

    renderAt('/dashboard');
    expect(await screen.findByText('SwipeHire Dashboard')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Sign Out' }));
    expect(await screen.findByText('Welcome back')).toBeInTheDocument();
    expect(localStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
  });
});
