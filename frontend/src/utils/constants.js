export const APP_NAME = import.meta.env.VITE_APP_NAME || 'SwipeHire';

export const ROUTES = {
  LOGIN: '/login',
  REGISTER: '/register',
  DASHBOARD: '/dashboard',
  DISCOVER: '/discover',
  SWIPE: '/swipe',
  PROFILE: '/profile',
  TRACKER: '/tracker',
};

export function cn(...classes) {
  return classes.filter(Boolean).join(' ');
}
