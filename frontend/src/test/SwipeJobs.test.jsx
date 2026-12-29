import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import SwipeJobs from '../pages/swipe_jobs';
import { matchingService, swipeService } from '../services/api';

vi.mock('../services/api', () => ({
  matchingService: { recommended: vi.fn() },
  swipeService: { record: vi.fn(), undo: vi.fn(), getSummary: vi.fn(), list: vi.fn() },
}));

const job = { id: 'job-1', title: 'Python Engineer', company: 'Example Co', match_score: 82,
  match_category: 'Excellent Match', reasons: ['Your Python skills match the job requirements.'] };

describe('SwipeJobs', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    matchingService.recommended
      .mockResolvedValueOnce({ data: { data: { items: [job] } } })
      .mockResolvedValue({ data: { data: { items: [] } } });
    swipeService.getSummary.mockResolvedValue({ data: { data: { like_count: 0, pass_count: 0 } } });
    swipeService.list.mockResolvedValue({ data: { data: { items: [] } } });
    swipeService.record.mockResolvedValue({ data: { data: {} } });
    swipeService.undo.mockResolvedValue({ data: { data: {} } });
  });

  it('shows explainable recommendations and persists the right swipe contract', async () => {
    render(<SwipeJobs />);
    expect(await screen.findByText('Python Engineer')).toBeInTheDocument();
    expect(screen.getByText('Your Python skills match the job requirements.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Like this job' }));
    await waitFor(() => expect(swipeService.record).toHaveBeenCalledWith('job-1', 'right'));
    expect(await screen.findByText('No more recommendations')).toBeInTheDocument();
  });

  it('passes the last card and restores it from persisted history', async () => {
    swipeService.list
      .mockResolvedValueOnce({ data: { data: { items: [] } } })
      .mockResolvedValueOnce({ data: { data: { items: [{ job_id: job.id, direction: 'left' }] } } });
    render(<SwipeJobs />);
    expect(screen.getByRole('status')).toHaveTextContent('Loading recommendations');
    fireEvent.click(await screen.findByRole('button', { name: 'Pass on this job' }));
    expect(swipeService.record).toHaveBeenCalledWith(job.id, 'left');
    const undo = await screen.findByRole('button', { name: 'Undo last swipe' });
    matchingService.recommended.mockResolvedValueOnce({ data: { data: { items: [job] } } });
    fireEvent.click(undo);
    expect(swipeService.undo).toHaveBeenCalledWith(job.id);
    expect(await screen.findByText(job.title)).toBeInTheDocument();
  });

  it('retries failed loads and preserves the card after a failed swipe', async () => {
    matchingService.recommended.mockReset()
      .mockRejectedValueOnce(new Error('Offline'))
      .mockResolvedValue({ data: { data: { items: [job] } } });
    swipeService.record.mockRejectedValueOnce(new Error('Offline'));
    render(<SwipeJobs />);
    fireEvent.click(await screen.findByRole('button', { name: 'Retry' }));
    fireEvent.click(await screen.findByRole('button', { name: 'Like this job' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Could not save your swipe');
    expect(screen.getByText(job.title)).toBeInTheDocument();
    expect(matchingService.recommended).toHaveBeenCalledTimes(2);
  });
});
