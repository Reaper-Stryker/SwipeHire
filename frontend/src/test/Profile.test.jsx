import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import ProfilePage from '../pages/profile/ProfilePage';
import { authService, resumeService } from '../services/api';

vi.mock('../services/api', () => ({
  authService: {
    me: vi.fn(),
    updateMe: vi.fn(),
  },
  resumeService: {
    getMe: vi.fn(),
    getParsed: vi.fn(),
    upload: vi.fn(),
    deleteMe: vi.fn(),
  },
}));

const baseUser = {
  id: 'u-1',
  full_name: 'Alex Rivera',
  email: 'alex@example.com',
  profile: {
    headline: 'CS Senior',
    location: 'Remote',
    experience_level: 'entry_level',
    preferred_roles: ['Backend Intern'],
    preferred_locations: ['Remote'],
    skills: ['Python'],
    bio: 'Building web apps.',
  },
};

const sampleParsed = {
  id: 'r-1',
  file_name: 'alex_resume.pdf',
  uploaded_at: '2026-12-27T10:00:00Z',
  is_ai_extracted: true,
  parsed_data: {
    skills: ['Python', 'FastAPI', 'PostgreSQL'],
    education: [
      {
        degree: 'B.Tech',
        institution: 'NIT',
        graduation_year: '2026',
      },
    ],
    work_experience: [
      { title: 'Backend Developer', snippet: 'Backend Developer at Nova Tech' },
    ],
    internships: [
      { title: 'Software Intern', snippet: 'Software Intern at Acme' },
    ],
    job_titles: ['Backend Developer', 'Software Intern'],
    years_of_experience: 2,
    years_of_experience_note: 'Extracted from an explicit statement in the resume.',
  },
};

const renderProfile = () =>
  render(
    <MemoryRouter>
      <ProfilePage />
    </MemoryRouter>
  );

describe('ProfilePage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    authService.me.mockResolvedValue({ data: { data: baseUser } });
    resumeService.getMe.mockRejectedValue({ response: { status: 404 } });
    resumeService.getParsed.mockRejectedValue({ response: { status: 404 } });
  });

  it('loads and displays user profile data', async () => {
    renderProfile();
    expect(await screen.findByDisplayValue('Alex Rivera')).toBeInTheDocument();
    expect(screen.getByDisplayValue('CS Senior')).toBeInTheDocument();
    expect(screen.getByText('Python')).toBeInTheDocument();
    expect(screen.getByText('Backend Intern')).toBeInTheDocument();
  });

  it('edits profile fields, adds a skill, and saves changes', async () => {
    authService.updateMe.mockResolvedValueOnce({
      data: {
        data: {
          ...baseUser,
          full_name: 'Alex M. Rivera',
          profile: {
            ...baseUser.profile,
            headline: 'Full-Stack Developer',
            skills: ['Python', 'React'],
          },
        },
      },
    });

    renderProfile();
    const nameInput = await screen.findByLabelText('Full Name');
    fireEvent.change(nameInput, { target: { value: 'Alex M. Rivera' } });
    fireEvent.change(screen.getByLabelText('Headline'), {
      target: { value: 'Full-Stack Developer' },
    });

    fireEvent.change(screen.getByLabelText('Skills'), {
      target: { value: 'React' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Add Skills' }));
    fireEvent.click(screen.getByRole('button', { name: 'Save Profile' }));

    expect(
      await screen.findByText('Profile saved successfully.')
    ).toBeInTheDocument();
    expect(authService.updateMe).toHaveBeenCalledWith(
      expect.objectContaining({
        full_name: 'Alex M. Rivera',
        headline: 'Full-Stack Developer',
        skills: ['Python', 'React'],
      })
    );
  });

  it('uploads a PDF resume and displays parsed information', async () => {
    resumeService.upload.mockResolvedValueOnce({
      data: {
        data: {
          id: 'r-1',
          file_name: 'alex_resume.pdf',
          file_size_bytes: 2048,
          parsed_skills: ['Python', 'FastAPI', 'PostgreSQL'],
          uploaded_at: '2026-12-27T10:00:00Z',
          parsed_data: sampleParsed.parsed_data,
          is_ai_extracted: true,
        },
      },
    });

    renderProfile();
    await screen.findByDisplayValue('Alex Rivera');

    const input = screen.getByLabelText('Upload PDF resume');
    const file = new File(['%PDF-1.4 sample'], 'alex_resume.pdf', {
      type: 'application/pdf',
    });
    fireEvent.change(input, { target: { files: [file] } });

    expect(
      await screen.findByText('Resume uploaded and parsed successfully.')
    ).toBeInTheDocument();
    expect(screen.getByText('alex_resume.pdf')).toBeInTheDocument();
    expect(screen.getByText('Auto-Extracted')).toBeInTheDocument();
    expect(screen.getByText('FastAPI')).toBeInTheDocument();
    expect(screen.getByText('B.Tech')).toBeInTheDocument();
    expect(screen.getByText('2 years')).toBeInTheDocument();
  });

  it('rejects non-PDF files client-side with an error message', async () => {
    renderProfile();
    await screen.findByDisplayValue('Alex Rivera');

    const input = screen.getByLabelText('Upload PDF resume');
    const file = new File(['hello'], 'notes.txt', { type: 'text/plain' });
    fireEvent.change(input, { target: { files: [file] } });

    expect(
      await screen.findByText('Only PDF files (.pdf) are supported.')
    ).toBeInTheDocument();
    expect(resumeService.upload).not.toHaveBeenCalled();
  });

  it('shows API error message when resume upload fails', async () => {
    resumeService.upload.mockRejectedValueOnce({
      response: { data: { message: 'No usable text could be extracted from this PDF.' } },
    });

    renderProfile();
    await screen.findByDisplayValue('Alex Rivera');

    const input = screen.getByLabelText('Upload PDF resume');
    const file = new File(['%PDF-1.4'], 'scanned.pdf', {
      type: 'application/pdf',
    });
    fireEvent.change(input, { target: { files: [file] } });

    expect(
      await screen.findByText('No usable text could be extracted from this PDF.')
    ).toBeInTheDocument();
  });

  it('displays existing parsed resume and allows deletion', async () => {
    resumeService.getMe.mockResolvedValueOnce({
      data: {
        data: {
          id: 'r-1',
          file_name: 'existing.pdf',
          file_size_bytes: 1024,
          parsed_skills: ['FastAPI'],
          uploaded_at: '2026-12-27T10:00:00Z',
        },
      },
    });
    resumeService.getParsed.mockResolvedValueOnce({
      data: { data: sampleParsed },
    });
    resumeService.deleteMe.mockResolvedValueOnce({
      data: { data: { deleted: true } },
    });

    renderProfile();
    expect(await screen.findByText('existing.pdf')).toBeInTheDocument();
    expect(screen.getByText('FastAPI')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'Delete' }));
    await waitFor(() => {
      expect(screen.getByText('Resume deleted.')).toBeInTheDocument();
    });
  });
});
