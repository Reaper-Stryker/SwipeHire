import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import DiscoverPage from '../pages/discover/DiscoverPage';
import { applicationsService, jobsService } from '../services/api';

vi.mock('../services/api', () => ({
  jobsService: {
    list: vi.fn(),
    getFilters: vi.fn(),
    getById: vi.fn(),
    getSources: vi.fn(),
  },
  applicationsService: { create: vi.fn() },
}));

const sampleFilters = {
  locations: ['Remote', 'Bengaluru, India'],
  job_types: ['internship', 'full_time'],
  work_modes: ['remote', 'hybrid'],
  experience_levels: ['internship', 'entry_level'],
  skills: ['Python', 'React'],
};

const sampleJob = {
  id: 'job-1',
  title: 'Software Engineering Intern',
  company: 'SampleTech Labs',
  location: 'Remote',
  job_type: 'internship',
  work_mode: 'remote',
  experience_level: 'internship',
  description: 'Build FastAPI APIs.',
  required_skills: ['Python', 'FastAPI'],
  source_name: 'SwipeHire Sample Dataset',
  apply_url: 'https://example.com/jobs/1',
};

const renderDiscover = () =>
  render(
    <MemoryRouter>
      <DiscoverPage />
    </MemoryRouter>
  );

describe('DiscoverPage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    jobsService.getFilters.mockResolvedValue({ data: { data: sampleFilters } });
    applicationsService.create.mockResolvedValue({ data: { data: {} } });
  });

  it('displays loading state and then renders jobs', async () => {
    jobsService.list.mockResolvedValueOnce({
      data: {
        data: {
          items: [sampleJob],
          page: 1,
          limit: 9,
          total: 1,
          total_pages: 1,
        },
      },
    });

    renderDiscover();
    expect(screen.getByText('Loading jobs...')).toBeInTheDocument();
    expect(await screen.findByText('Software Engineering Intern')).toBeInTheDocument();
    expect(screen.getByText('SampleTech Labs')).toBeInTheDocument();
    expect(screen.getByText('Source: SwipeHire Sample Dataset')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Apply/i })).toHaveAttribute(
      'href',
      'https://example.com/jobs/1'
    );
  });

  it('supports search and filter queries', async () => {
    jobsService.list.mockResolvedValue({
      data: {
        data: { items: [sampleJob], page: 1, limit: 9, total: 1, total_pages: 1 },
      },
    });

    renderDiscover();
    await screen.findByText('Software Engineering Intern');

    fireEvent.change(screen.getByLabelText('Search jobs'), {
      target: { value: 'backend' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Search' }));

    await waitFor(() => {
      expect(jobsService.list).toHaveBeenCalledWith(
        { search: 'backend', page: 1, limit: 9, sort: 'newest' },
        { signal: expect.any(AbortSignal) }
      );
    });

    fireEvent.change(screen.getByLabelText('Work mode filter'), {
      target: { value: 'remote' },
    });
    await waitFor(() => {
      expect(jobsService.list).toHaveBeenCalledWith(
        { search: 'backend', work_mode: 'remote', page: 1, limit: 9, sort: 'newest' },
        { signal: expect.any(AbortSignal) }
      );
    });
  });

  it('supports pagination across pages', async () => {
    jobsService.list
      .mockResolvedValueOnce(
        { data: { data: { items: [sampleJob], page: 1, limit: 9, total: 12, total_pages: 2 } } }
      )
      .mockResolvedValueOnce(
        {
          data: {
            data: {
              items: [{ ...sampleJob, id: 'job-2', title: 'Data Engineer' }],
              page: 2,
              limit: 9,
              total: 12,
              total_pages: 2,
            },
          }
        }
      );

    renderDiscover();
    await screen.findByText('Software Engineering Intern');
    expect(screen.getByText('Page 1 of 2 (12 total)')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Next/i }));
    expect(await screen.findByText('Data Engineer')).toBeInTheDocument();
    expect(jobsService.list).toHaveBeenLastCalledWith(
      { page: 2, limit: 9, sort: 'newest' },
      { signal: expect.any(AbortSignal) }
    );
  });

  it('saves a job to the authenticated application tracker', async () => {
    jobsService.list.mockResolvedValue({
      data: { data: { items: [sampleJob], page: 1, limit: 9, total: 1, total_pages: 1 } },
    });
    renderDiscover();
    await screen.findByText('Software Engineering Intern');
    fireEvent.click(screen.getByRole('button', { name: 'Save' }));
    await waitFor(() => expect(applicationsService.create).toHaveBeenCalledWith({
      job_id: 'job-1', status: 'saved',
    }));
    expect(await screen.findByRole('button', { name: 'Saved' })).toBeDisabled();
  });

  it('renders empty state when no jobs match', async () => {
    jobsService.list.mockResolvedValueOnce({
      data: {
        data: { items: [], page: 1, limit: 9, total: 0, total_pages: 1 },
      },
    });

    renderDiscover();
    expect(await screen.findByText('No jobs found')).toBeInTheDocument();
  });

  it('displays API error state with retry', async () => {
    jobsService.list
      .mockRejectedValueOnce({ response: { data: { message: 'Database unavailable.' } } })
      .mockResolvedValueOnce(
        {
          data: {
            data: { items: [sampleJob], page: 1, limit: 9, total: 1, total_pages: 1 },
          }
        }
      );

    renderDiscover();
    expect(await screen.findByText('Database unavailable.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Retry/i }));
    expect(await screen.findByText('Software Engineering Intern')).toBeInTheDocument();
  });

  it('ignores stale responses and aborts superseded requests on rapid filter changes', async () => {
    let resolveFirst;
    let firstSignal;
    let resolveSecond;

    jobsService.list
      .mockImplementationOnce((_params, config) => {
        firstSignal = config?.signal;
        return new Promise((resolve) => {
          resolveFirst = resolve;
        });
      })
      .mockImplementationOnce(
        (_params, config) =>
          new Promise((resolve) => {
            resolveSecond = resolve;
          })
      );

    renderDiscover();
    // Rapidly change work mode filter before the first request completes
    await waitFor(() => {
      expect(
        screen.getByLabelText('Work mode filter').querySelector('option[value="remote"]')
      ).toBeTruthy();
    });
    fireEvent.change(screen.getByLabelText('Work mode filter'), {
      target: { value: 'remote' },
    });

    await waitFor(() => {
      expect(jobsService.list).toHaveBeenCalledTimes(2);
    });
    expect(firstSignal?.aborted).toBe(true);

    // Resolve the newer request first
    resolveSecond({
      data: {
        data: {
          items: [{ ...sampleJob, id: 'latest', title: 'Latest Remote Role' }],
          page: 1,
          limit: 9,
          total: 1,
          total_pages: 1,
        },
      },
    });
    expect(await screen.findByText('Latest Remote Role')).toBeInTheDocument();

    // Now resolve the older stale request — UI must NOT revert
    resolveFirst({
      data: {
        data: {
          items: [{ ...sampleJob, id: 'stale', title: 'Stale Old Role' }],
          page: 1,
          limit: 9,
          total: 1,
          total_pages: 1,
        },
      },
    });
    await waitFor(() => {
      expect(screen.queryByText('Stale Old Role')).not.toBeInTheDocument();
    });
    expect(screen.getByText('Latest Remote Role')).toBeInTheDocument();
  });
});
