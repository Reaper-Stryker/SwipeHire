# SwipeHire Database Schema

SwipeHire uses **PostgreSQL** (compatible with Supabase) via **SQLAlchemy 2.x** ORM and **Alembic** migrations.

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o| USER_PROFILES : has
    USERS ||--o{ RESUMES : uploads
    USERS ||--o{ SWIPE_ACTIONS : performs
    USERS ||--o{ APPLICATIONS : tracks
    JOB_SOURCES ||--o{ JOBS : provides
    JOBS ||--o{ SWIPE_ACTIONS : receives
    JOBS ||--o{ APPLICATIONS : referenced_in
```

## Entities

### 1. `users` (`User`)
Core authentication and account identity table.
- `id` (UUID, PK)
- `email` (String, unique, indexed, not null)
- `hashed_password` (String, not null)
- `full_name` (String, not null)
- `is_active` (Boolean, default `true`)
- `created_at` (DateTime TZ)
- `updated_at` (DateTime TZ)

### 2. `user_profiles` (`UserProfile`)
Extended career preferences and skills used for matching. One-to-one with `users`.
- `id` (UUID, PK)
- `user_id` (UUID, FK → `users.id`, unique, cascade delete)
- `headline` (String, nullable)
- `location` (String, nullable)
- `experience_level` (String, nullable — e.g., `internship`, `entry_level`, `junior`, `mid`)
- `preferred_roles` (JSON, default `[]`)
- `preferred_locations` (JSON, default `[]`)
- `skills` (JSON, default `[]`)
- `bio` (Text, nullable)
- `created_at` / `updated_at` (DateTime TZ)

### 3. `resumes` (`Resume`)
Tracks uploaded resumes and parsed output from `ai_engine`. Never commit actual PDF files to Git; store file references/paths securely outside public static directories.
- `id` (UUID, PK)
- `user_id` (UUID, FK → `users.id`, cascade delete)
- `file_name` (String, not null — sanitized display filename only)
- `storage_path` (String, not null — server-generated UUID path inside `UPLOAD_DIR`)
- `file_size_bytes` (Integer, nullable)
- `extracted_text` (Text, nullable)
- `parsed_skills` (JSON, default `[]`)
- `parsed_data` (JSON, default `{}` — structured auto-extracted fields: skills, education, work_experience, internships, job_titles, years_of_experience)
- `is_primary` (Boolean, default `true`)
- `uploaded_at` (DateTime TZ)

### 4. `job_sources` (`JobSource`)
Registry of permitted external job/internship data sources.
- `id` (UUID, PK)
- `name` (String, unique, not null)
- `base_url` (String, nullable)
- `source_type` (String, default `api` — e.g., `api`, `rss`, `manual`)
- `attribution_text` (String, nullable — required display attribution when mandated by the source)
- `is_active` (Boolean, default `true`)
- `last_synced_at` (DateTime TZ, nullable)
- `last_sync_status` (String, nullable — `success`, `partial`, `failed`)
- `last_sync_error` (Text, nullable)
- `created_at` (DateTime TZ)

### 5. `jobs` (`Job`)
Normalized job and internship listings aggregated from `job_sources`.
- `id` (UUID, PK)
- `source_id` (UUID, FK → `job_sources.id`, nullable, set null)
- `source_name` (String, nullable — denormalized attribution fallback if source row is removed)
- `external_id` (String, nullable, indexed — ID assigned by the upstream source)
- `content_hash` (String(64), nullable, indexed — SHA-256 fingerprint for duplicate detection when `external_id` is absent or across sources)
- `title` (String, not null, indexed)
- `company` (String, not null, indexed)
- `location` (String, nullable)
- `job_type` (String, nullable — e.g., `internship`, `full_time`, `part_time`, `contract`)
- `experience_level` (String, nullable, indexed — e.g., `internship`, `entry_level`, `junior`, `mid`, `senior`)
- `work_mode` (String, nullable, indexed — `remote`, `hybrid`, `onsite`)
- `is_remote` (Boolean, default `false`)
- `salary_range` (String, nullable)
- `description` (Text, nullable)
- `required_skills` (JSON, default `[]`)
- `apply_url` (String, not null — original external application link)
- `source_url` (String, nullable — original listing page URL when distinct from `apply_url`)
- `is_active` (Boolean, default `true`, indexed — set `false` when listing closes/expires)
- `posted_at` (DateTime TZ, nullable)
- `expires_at` (DateTime TZ, nullable, indexed — listing expiration timestamp)
- `created_at` / `updated_at` (DateTime TZ)
- Unique constraint: `(source_id, external_id)` (`uq_job_source_external_id`)

### 6. `swipe_actions` (`SwipeAction`)
Records each user's swipe decision (`left` or `right`) on a specific job.
- `id` (UUID, PK)
- `user_id` (UUID, FK → `users.id`, cascade delete)
- `job_id` (UUID, FK → `jobs.id`, cascade delete)
- `direction` (String, not null — `left` or `right`)
- `match_score` (Float, nullable)
- `created_at` (DateTime TZ)
- Unique constraint: `(user_id, job_id)`

### 7. `applications` (`Application`)
Tracks a user's application pipeline for saved/interested jobs.
- `id` (UUID, PK)
- `user_id` (UUID, FK → `users.id`, cascade delete)
- `job_id` (UUID, FK → `jobs.id`, cascade delete)
- `status` (String, default `saved` — `saved`, `applied`, `interviewing`, `offer`, `rejected`)
- `match_score` (Float, nullable)
- `notes` (Text, nullable)
- `applied_at` (DateTime TZ, nullable)
- `created_at` / `updated_at` (DateTime TZ)
- Unique constraint: `(user_id, job_id)`

## Notes on Supabase Compatibility

- All tables use standard PostgreSQL types (`UUID`, `JSON`, `DateTime(timezone=True)`).
- Set `DATABASE_URL` in `backend/.env` using your Supabase connection string (`postgresql+psycopg://...`).
- Never hardcode database credentials in source files.
