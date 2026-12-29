import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import TrackerPage from '../pages/tracker/TrackerPage';
import { applicationsService } from '../services/api';

vi.mock('../services/api', () => ({
  applicationsService: { list: vi.fn(), update: vi.fn() },
}));

const trackedJob = {
  id: 'app-1', status: 'saved', notes: 'Apply this week', updated_at: '2026-12-28T00:00:00Z',
  job: { id: 'job-1', title: 'Backend Intern', company: 'Sample Co', location: 'Remote' },
};

describe('TrackerPage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    applicationsService.list.mockResolvedValue({ data: { data: { items: [trackedJob], status_counts: { saved: 1 }, total: 1 } } });
    applicationsService.update.mockResolvedValue({ data: { data: trackedJob } });
  });

  it('loads job details, updates status and saves notes through the API', async () => {
    render(<TrackerPage />);
    expect(await screen.findByText('Backend Intern')).toBeInTheDocument();
    expect(screen.getByText('Sample Co')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Status for Backend Intern'), { target: { value: 'applied' } });
    await waitFor(() => expect(applicationsService.update).toHaveBeenCalledWith('app-1', { status: 'applied' }));
    fireEvent.change(screen.getByLabelText('Notes for Backend Intern'), { target: { value: 'Sent application' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save notes' }));
    await waitFor(() => expect(applicationsService.update).toHaveBeenCalledWith('app-1', { notes: 'Sent application' }));
  });

  it('shows an empty state when the API has no tracked jobs', async () => {
    applicationsService.list.mockResolvedValueOnce({ data: { data: { items: [], status_counts: {}, total: 0 } } });
    render(<TrackerPage />);
    expect(await screen.findByText('Your tracker is empty')).toBeInTheDocument();
  });

  it('retries failed loads and keeps notes after a failed save', async () => {
    applicationsService.list.mockRejectedValueOnce(new Error('Offline'));
    applicationsService.update.mockRejectedValueOnce(new Error('Offline'));
    render(<TrackerPage />);
    expect(screen.getByRole('status')).toHaveTextContent('Loading your applications');
    fireEvent.click(await screen.findByRole('button', { name: 'Retry' }));
    const notes = await screen.findByLabelText('Notes for Backend Intern');
    fireEvent.change(notes, { target: { value: 'Draft' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save notes' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Could not update this application');
    expect(notes).toHaveValue('Draft');
  });
});
