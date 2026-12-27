import { useEffect, useRef, useState } from 'react';
import {
  Briefcase,
  CheckCircle2,
  FileText,
  GraduationCap,
  Save,
  Sparkles,
  Trash2,
  UploadCloud,
} from 'lucide-react';
import PageHeader from '../../components/common/PageHeader';
import TagInput from '../../components/profile/TagInput';
import Badge from '../../components/ui/Badge';
import Card from '../../components/ui/Card';
import { authService, resumeService } from '../../services/api';

const EXPERIENCE_LEVELS = [
  { value: '', label: 'Select experience level' },
  { value: 'student', label: 'Student' },
  { value: 'internship', label: 'Internship' },
  { value: 'entry_level', label: 'Entry Level (0–1 yrs)' },
  { value: 'junior', label: 'Junior (1–3 yrs)' },
  { value: 'mid', label: 'Mid-Level (3–5 yrs)' },
  { value: 'senior', label: 'Senior (5+ yrs)' },
];

function formatBytes(bytes) {
  if (!bytes && bytes !== 0) return '';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function ProfilePage() {
  const fileInputRef = useRef(null);

  const [isLoadingProfile, setIsLoadingProfile] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [profileMessage, setProfileMessage] = useState('');
  const [profileError, setProfileError] = useState('');

  const [form, setForm] = useState({
    full_name: '',
    headline: '',
    location: '',
    experience_level: '',
    preferred_roles: [],
    preferred_locations: [],
    skills: [],
    bio: '',
  });

  const [resume, setResume] = useState(null);
  const [parsedResume, setParsedResume] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isDeletingResume, setIsDeletingResume] = useState(false);
  const [resumeMessage, setResumeMessage] = useState('');
  const [resumeError, setResumeError] = useState('');

  useEffect(() => {
    let active = true;

    async function loadData() {
      setIsLoadingProfile(true);
      setProfileError('');
      try {
        const res = await authService.me();
        if (!active) return;
        const user = res.data?.data;
        const profile = user?.profile || {};
        setForm({
          full_name: user?.full_name || '',
          headline: profile.headline || '',
          location: profile.location || '',
          experience_level: profile.experience_level || '',
          preferred_roles: profile.preferred_roles || [],
          preferred_locations: profile.preferred_locations || [],
          skills: profile.skills || [],
          bio: profile.bio || '',
        });
      } catch (err) {
        if (!active) return;
        setProfileError(
          err.response?.data?.message || 'Unable to load your profile.'
        );
      } finally {
        if (active) setIsLoadingProfile(false);
      }

      try {
        const [metaRes, parsedRes] = await Promise.all([
          resumeService.getMe(),
          resumeService.getParsed(),
        ]);
        if (!active) return;
        setResume(metaRes.data?.data || null);
        setParsedResume(parsedRes.data?.data || null);
      } catch (err) {
        if (!active) return;
        // 404 simply means the user has not uploaded a resume yet
        if (err.response?.status !== 404) {
          setResumeError(
            err.response?.data?.message || 'Unable to load resume details.'
          );
        }
      }
    }

    loadData();
    return () => {
      active = false;
    };
  }, []);

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setProfileMessage('');
    setProfileError('');

    if (!form.full_name.trim()) {
      setProfileError('Full name is required.');
      return;
    }

    setIsSaving(true);
    try {
      const payload = {
        full_name: form.full_name.trim(),
        headline: form.headline.trim() || null,
        location: form.location.trim() || null,
        experience_level: form.experience_level || null,
        preferred_roles: form.preferred_roles,
        preferred_locations: form.preferred_locations,
        skills: form.skills,
        bio: form.bio.trim() || null,
      };
      const res = await authService.updateMe(payload);
      const updated = res.data?.data;
      if (updated) {
        const p = updated.profile || {};
        setForm({
          full_name: updated.full_name || '',
          headline: p.headline || '',
          location: p.location || '',
          experience_level: p.experience_level || '',
          preferred_roles: p.preferred_roles || [],
          preferred_locations: p.preferred_locations || [],
          skills: p.skills || [],
          bio: p.bio || '',
        });
      }
      setProfileMessage('Profile saved successfully.');
    } catch (err) {
      setProfileError(
        err.response?.data?.message || 'Unable to save profile changes.'
      );
    } finally {
      setIsSaving(false);
    }
  };

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setResumeMessage('');
    setResumeError('');

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setResumeError('Only PDF files (.pdf) are supported.');
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }

    setIsUploading(true);
    setUploadProgress(0);
    try {
      const res = await resumeService.upload(file, (event) => {
        if (event.total) {
          setUploadProgress(Math.round((event.loaded * 100) / event.total));
        }
      });
      const data = res.data?.data;
      setResume({
        id: data?.id,
        file_name: data?.file_name,
        file_size_bytes: data?.file_size_bytes,
        parsed_skills: data?.parsed_skills || [],
        uploaded_at: data?.uploaded_at,
      });
      setParsedResume({
        id: data?.id,
        file_name: data?.file_name,
        uploaded_at: data?.uploaded_at,
        extraction_method: data?.extraction_method || 'rule_based',
        is_ai_extracted: Boolean(data?.is_ai_extracted),
        parsed_data: data?.parsed_data || {},
      });
      setUploadProgress(100);
      setResumeMessage('Resume uploaded and parsed successfully.');
    } catch (err) {
      setResumeError(
        err.response?.data?.message ||
          'Failed to upload resume. Please ensure it is a valid text-based PDF.'
      );
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleDeleteResume = async () => {
    setResumeMessage('');
    setResumeError('');
    setIsDeletingResume(true);
    try {
      await resumeService.deleteMe();
      setResume(null);
      setParsedResume(null);
      setResumeMessage('Resume deleted.');
    } catch (err) {
      setResumeError(
        err.response?.data?.message || 'Unable to delete resume.'
      );
    } finally {
      setIsDeletingResume(false);
    }
  };

  const parsed = parsedResume?.parsed_data || {};
  const extractedSkills = parsed.skills || [];
  const extractedEducation = parsed.education || [];
  const extractedExperience = parsed.work_experience || [];
  const extractedInternships = parsed.internships || [];
  const extractedTitles = parsed.job_titles || [];

  return (
    <div>
      <PageHeader
        title="User Profile & Resume"
        subtitle="Manage your manual profile preferences and upload your PDF resume for automatic extraction."
        badge={<Badge variant="indigo">Profile &amp; Resume</Badge>}
      />

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Manual Profile Form */}
        <div className="lg:col-span-2">
          <Card>
            <div className="mb-5 flex items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Profile Information
                </h2>
                <p className="mt-0.5 text-xs text-slate-400">
                  Manually entered details used for job recommendations.
                </p>
              </div>
              <Badge variant="default">Manual Entry</Badge>
            </div>

            {profileError && (
              <div
                role="alert"
                className="mb-4 rounded-xl border border-rose-500/40 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-300"
              >
                {profileError}
              </div>
            )}
            {profileMessage && (
              <div
                role="status"
                className="mb-4 flex items-center gap-2 rounded-xl border border-emerald-500/40 bg-emerald-500/10 px-3.5 py-2.5 text-xs text-emerald-300"
              >
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                {profileMessage}
              </div>
            )}

            {isLoadingProfile ? (
              <p className="py-6 text-sm text-slate-400">Loading profile...</p>
            ) : (
              <form className="space-y-4" onSubmit={handleSaveProfile}>
                <div className="grid gap-4 sm:grid-cols-2">
                  <div>
                    <label
                      htmlFor="profile-full-name"
                      className="mb-1.5 block text-xs font-medium text-slate-300"
                    >
                      Full Name
                    </label>
                    <input
                      id="profile-full-name"
                      type="text"
                      value={form.full_name}
                      onChange={(e) =>
                        setForm({ ...form, full_name: e.target.value })
                      }
                      className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="profile-location"
                      className="mb-1.5 block text-xs font-medium text-slate-300"
                    >
                      Location
                    </label>
                    <input
                      id="profile-location"
                      type="text"
                      value={form.location}
                      onChange={(e) =>
                        setForm({ ...form, location: e.target.value })
                      }
                      placeholder="e.g., Bengaluru / Remote"
                      className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                    />
                  </div>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div>
                    <label
                      htmlFor="profile-headline"
                      className="mb-1.5 block text-xs font-medium text-slate-300"
                    >
                      Headline
                    </label>
                    <input
                      id="profile-headline"
                      type="text"
                      value={form.headline}
                      onChange={(e) =>
                        setForm({ ...form, headline: e.target.value })
                      }
                      placeholder="e.g., Computer Science Senior"
                      className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="profile-experience-level"
                      className="mb-1.5 block text-xs font-medium text-slate-300"
                    >
                      Experience Level
                    </label>
                    <select
                      id="profile-experience-level"
                      value={form.experience_level}
                      onChange={(e) =>
                        setForm({ ...form, experience_level: e.target.value })
                      }
                      className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-indigo-500 focus:outline-none"
                    >
                      {EXPERIENCE_LEVELS.map((opt) => (
                        <option key={opt.value} value={opt.value}>
                          {opt.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <TagInput
                  id="profile-skills"
                  label="Skills"
                  values={form.skills}
                  onChange={(skills) => setForm({ ...form, skills })}
                  placeholder="Add a skill (e.g., Python, React)"
                />

                <TagInput
                  id="profile-roles"
                  label="Preferred Roles"
                  values={form.preferred_roles}
                  onChange={(preferred_roles) =>
                    setForm({ ...form, preferred_roles })
                  }
                  placeholder="Add a role (e.g., Backend Intern)"
                />

                <TagInput
                  id="profile-locations"
                  label="Preferred Locations"
                  values={form.preferred_locations}
                  onChange={(preferred_locations) =>
                    setForm({ ...form, preferred_locations })
                  }
                  placeholder="Add a location (e.g., Remote)"
                />

                <div>
                  <label
                    htmlFor="profile-bio"
                    className="mb-1.5 block text-xs font-medium text-slate-300"
                  >
                    Short Bio
                  </label>
                  <textarea
                    id="profile-bio"
                    rows={3}
                    value={form.bio}
                    onChange={(e) => setForm({ ...form, bio: e.target.value })}
                    placeholder="Briefly describe your background and target roles..."
                    className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>

                <div className="pt-2">
                  <button
                    type="submit"
                    disabled={isSaving}
                    className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    <Save className="h-4 w-4" />
                    {isSaving ? 'Saving...' : 'Save Profile'}
                  </button>
                </div>
              </form>
            )}
          </Card>
        </div>

        {/* Resume Upload Card */}
        <div className="space-y-6">
          <Card className="border-dashed border-slate-700">
            <h2 className="text-base font-semibold text-white">
              Resume Upload (PDF)
            </h2>
            <p className="mt-1 text-xs text-slate-400">
              Text-based PDF only. Files are stored privately and parsed with
              PyMuPDF.
            </p>

            {resumeError && (
              <div
                role="alert"
                className="mt-4 rounded-xl border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs text-rose-300"
              >
                {resumeError}
              </div>
            )}
            {resumeMessage && (
              <div
                role="status"
                className="mt-4 rounded-xl border border-emerald-500/40 bg-emerald-500/10 px-3 py-2 text-xs text-emerald-300"
              >
                {resumeMessage}
              </div>
            )}

            <input
              ref={fileInputRef}
              id="resume-file-input"
              type="file"
              accept="application/pdf,.pdf"
              onChange={handleFileChange}
              className="sr-only"
              aria-label="Upload PDF resume"
            />

            {resume ? (
              <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/70 p-3.5">
                <div className="flex items-start gap-2.5">
                  <FileText className="mt-0.5 h-5 w-5 shrink-0 text-indigo-400" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium text-white">
                      {resume.file_name}
                    </p>
                    <p className="mt-0.5 text-xs text-slate-400">
                      {formatBytes(resume.file_size_bytes)}
                      {resume.uploaded_at
                        ? ` · ${new Date(resume.uploaded_at).toLocaleDateString()}`
                        : ''}
                    </p>
                  </div>
                </div>

                <div className="mt-4 flex flex-wrap gap-2">
                  <button
                    type="button"
                    disabled={isUploading}
                    onClick={() => fileInputRef.current?.click()}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-indigo-500 hover:text-white disabled:opacity-60"
                  >
                    <UploadCloud className="h-3.5 w-3.5" />
                    Replace PDF
                  </button>
                  <button
                    type="button"
                    disabled={isDeletingResume}
                    onClick={handleDeleteResume}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/40 bg-rose-500/10 px-3 py-1.5 text-xs font-medium text-rose-300 transition hover:bg-rose-500/20 disabled:opacity-60"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                    {isDeletingResume ? 'Deleting...' : 'Delete'}
                  </button>
                </div>
              </div>
            ) : (
              <div className="mt-5 flex flex-col items-center justify-center rounded-xl border border-slate-800 bg-slate-950/50 px-4 py-6 text-center">
                <UploadCloud className="mb-2.5 h-8 w-8 text-indigo-400" />
                <p className="text-xs text-slate-400">No resume uploaded yet.</p>
                <button
                  type="button"
                  disabled={isUploading}
                  onClick={() => fileInputRef.current?.click()}
                  className="mt-3 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-medium text-white transition hover:bg-indigo-500 disabled:opacity-60"
                >
                  {isUploading ? 'Uploading...' : 'Select PDF Resume'}
                </button>
              </div>
            )}

            {isUploading && (
              <div className="mt-4">
                <div className="mb-1 flex justify-between text-xs text-slate-400">
                  <span>Uploading &amp; parsing...</span>
                  <span>{uploadProgress}%</span>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                  <div
                    className="h-full bg-indigo-500 transition-all"
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
              </div>
            )}
          </Card>

          {/* Auto-Extracted Resume Information */}
          {parsedResume && (
            <Card>
              <div className="mb-4 flex items-center justify-between gap-2">
                <h2 className="flex items-center gap-1.5 text-sm font-semibold text-white">
                  <Sparkles className="h-4 w-4 text-indigo-400" />
                  Extracted Resume Data
                </h2>
                <Badge variant="indigo">Rule-Based</Badge>
              </div>

              <p className="mb-4 text-xs text-slate-400">
                Extracted from your text-based PDF using PyMuPDF and rule-based
                pattern matching (no OCR or AI model). Please review carefully.
              </p>

              <div className="space-y-4 text-xs">
                <div>
                  <p className="mb-1.5 font-medium text-slate-300">
                    Detected Skills
                  </p>
                  {extractedSkills.length > 0 ? (
                    <div className="flex flex-wrap gap-1.5">
                      {extractedSkills.map((skill) => (
                        <Badge key={skill} variant="success">
                          {skill}
                        </Badge>
                      ))}
                    </div>
                  ) : (
                    <p className="text-slate-500">No skills detected.</p>
                  )}
                </div>

                <div>
                  <p className="mb-1.5 font-medium text-slate-300">
                    Estimated Years of Experience
                  </p>
                  <p className="text-slate-200">
                    {parsed.years_of_experience !== null &&
                    parsed.years_of_experience !== undefined
                      ? `${parsed.years_of_experience} years`
                      : 'Not confidently detected'}
                  </p>
                  {parsed.years_of_experience_note && (
                    <p className="mt-0.5 text-[11px] text-slate-500">
                      {parsed.years_of_experience_note}
                    </p>
                  )}
                </div>

                {extractedTitles.length > 0 && (
                  <div>
                    <p className="mb-1.5 font-medium text-slate-300">
                      Detected Job Titles
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {extractedTitles.map((title) => (
                        <Badge key={title}>{title}</Badge>
                      ))}
                    </div>
                  </div>
                )}

                <div>
                  <p className="mb-1.5 flex items-center gap-1 font-medium text-slate-300">
                    <GraduationCap className="h-3.5 w-3.5" /> Education
                  </p>
                  {extractedEducation.length > 0 ? (
                    <ul className="space-y-1.5 text-slate-300">
                      {extractedEducation.map((edu, idx) => (
                        <li
                          key={idx}
                          className="rounded-lg border border-slate-800 bg-slate-950/60 px-2.5 py-2"
                        >
                          <p className="font-medium text-white">
                            {edu.degree || 'Degree not detected'}
                          </p>
                          <p className="text-slate-400">
                            {edu.institution || 'Institution not detected'}
                            {edu.graduation_year
                              ? ` · ${edu.graduation_year}`
                              : ''}
                          </p>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-slate-500">No education entries detected.</p>
                  )}
                </div>

                <div>
                  <p className="mb-1.5 flex items-center gap-1 font-medium text-slate-300">
                    <Briefcase className="h-3.5 w-3.5" /> Experience &amp;
                    Internships
                  </p>
                  {extractedExperience.length === 0 &&
                  extractedInternships.length === 0 ? (
                    <p className="text-slate-500">
                      No experience or internship entries detected.
                    </p>
                  ) : (
                    <ul className="space-y-1.5 text-slate-300">
                      {extractedInternships.map((item, idx) => (
                        <li
                          key={`intern-${idx}`}
                          className="rounded-lg border border-slate-800 bg-slate-950/60 px-2.5 py-2"
                        >
                          <p className="font-medium text-indigo-300">
                            {item.title} (Internship)
                          </p>
                          <p className="text-slate-400">{item.snippet}</p>
                        </li>
                      ))}
                      {extractedExperience.map((item, idx) => (
                        <li
                          key={`exp-${idx}`}
                          className="rounded-lg border border-slate-800 bg-slate-950/60 px-2.5 py-2"
                        >
                          <p className="font-medium text-white">{item.title}</p>
                          <p className="text-slate-400">{item.snippet}</p>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
