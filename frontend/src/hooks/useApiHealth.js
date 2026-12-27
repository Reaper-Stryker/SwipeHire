import { useEffect, useState } from 'react';
import { healthService } from '../services/api';

/**
 * Checks backend API availability for the dashboard status indicator.
 */
export function useApiHealth() {
  const [status, setStatus] = useState('checking'); // 'checking' | 'online' | 'offline'
  const [databaseConfigured, setDatabaseConfigured] = useState(false);

  useEffect(() => {
    let active = true;
    healthService
      .check()
      .then((res) => {
        if (!active) return;
        setStatus('online');
        setDatabaseConfigured(Boolean(res.data?.data?.database_configured));
      })
      .catch(() => {
        if (!active) return;
        setStatus('offline');
      });

    return () => {
      active = false;
    };
  }, []);

  return { status, databaseConfigured };
}
