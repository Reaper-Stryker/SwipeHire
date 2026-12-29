# SwipeHire API Contracts (v1)

Base URL (local development): `http://localhost:8000/api/v1`

Interactive OpenAPI/Swagger UI: `http://localhost:8000/docs`

> **Status:** Auth, Profile, Resume (PyMuPDF + rule-based extraction; `extraction_method: "rule_based"`, `is_ai_extracted: false`), and Jobs (`GET /jobs`, `GET /jobs/filters`, `GET /jobs/sources`, admin-only `GET /jobs/sources/diagnostics`, admin-only `POST /jobs/import`, `GET /jobs/{job_id}`) are implemented. Matching, swipes and applications require a bearer token.
>
> **Note on source diagnostics:** `GET /api/v1/jobs/sources` omits raw exception messages (`last_sync_error`). Use admin-only `GET /api/v1/jobs/sources/diagnostics` for internal sync errors.
>
> **Important:** Shared payload structures, HTTP methods, and URL paths must be agreed upon by affected team members before modifying them in a Pull Request.

## Standard Response Envelope

All JSON responses should follow a consistent shape where appropriate:

```json
{
  "success": true,
  "message": "Human-readable message",
  "data": {}
}
```

Error response shape:

```json
{
  "success": false,
  "message": "Error summary",
  "error": {
    "code": "ERROR_CODE",
    "details": null
  }
}
```

## Authentication Convention

Protected endpoints expect a Bearer JWT token in the header:

```http
Authorization: Bearer <access_token>
```

---

## Endpoints

### 0. Health Check
- **Method:** `GET`
- **URL:** `/api/v1/health`
- **Auth Required:** No
- **Purpose:** Verify the API server is running and report database configuration status.
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "SwipeHire API is running",
  "data": {
    "status": "ok",
    "environment": "development",
    "database_configured": false
  }
}
```

---

### 1. Register User
- **Method:** `POST`
- **URL:** `/api/v1/auth/register`
- **Auth Required:** No
- **Purpose:** Create a new user account.
- **Expected Request Body:**
```json
{
  "full_name": "Alex Rivera",
  "email": "alex@example.com",
  "password": "StrongPassword123!"
}
```
- **Expected Response (`201 Created`):**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "id": "uuid",
    "full_name": "Alex Rivera",
    "email": "alex@example.com",
    "access_token": "jwt-token",
    "token_type": "bearer"
  }
}
```

---

### 2. Login User
- **Method:** `POST`
- **URL:** `/api/v1/auth/login`
- **Auth Required:** No
- **Purpose:** Authenticate user credentials and issue a JWT access token.
- **Expected Request Body:**
```json
{
  "email": "alex@example.com",
  "password": "StrongPassword123!"
}
```
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "jwt-token",
    "token_type": "bearer",
    "user": {
      "id": "uuid",
      "full_name": "Alex Rivera",
      "email": "alex@example.com"
    }
  }
}
```

---

### 3. Get Current User Profile
- **Method:** `GET`
- **URL:** `/api/v1/users/me`
- **Auth Required:** Yes (`Bearer JWT`)
- **Purpose:** Retrieve the authenticated user's account and profile preferences.
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Profile fetched successfully",
  "data": {
    "id": "uuid",
    "full_name": "Alex Rivera",
    "email": "alex@example.com",
    "profile": {
      "headline": "Computer Science Senior",
      "location": "Remote",
      "preferred_roles": ["Software Engineer", "Backend Intern"],
      "preferred_locations": ["Remote", "Bengaluru"],
      "skills": ["Python", "FastAPI", "React", "PostgreSQL"],
      "experience_level": "entry_level"
    }
  }
}
```

---

### 4. Update Current User Profile
- **Method:** `PUT`
- **URL:** `/api/v1/users/me`
- **Auth Required:** Yes (`Bearer JWT`)
- **Purpose:** Update profile details and job preferences.
- **Expected Request Body:**
```json
{
  "full_name": "Alex Rivera",
  "headline": "Full-Stack Developer",
  "location": "Remote",
  "preferred_roles": ["Full-Stack Developer"],
  "preferred_locations": ["Remote"],
  "skills": ["React", "Python", "FastAPI"],
  "experience_level": "junior"
}
```
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Profile updated successfully",
  "data": {
    "id": "uuid",
    "updated_at": "2026-12-27T10:00:00Z"
  }
}
```

---

### 5. List Jobs
- **Method:** `GET`
- **URL:** `/api/v1/jobs`
- **Auth Required:** Optional (recommended for personalized filtering)
- **Purpose:** List aggregated jobs and internships with pagination and optional filters (`search`, `location`, `job_type`, `remote`, `page`, `limit`).
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Jobs retrieved successfully",
  "data": {
    "items": [
      {
        "id": "uuid",
        "title": "Software Engineering Intern",
        "company": "Acme Corp",
        "location": "Remote",
        "job_type": "internship",
        "source_name": "Example API",
        "apply_url": "https://example.com/jobs/123",
        "posted_at": "2026-12-25T08:00:00Z"
      }
    ],
    "page": 1,
    "limit": 20,
    "total": 1
  }
}
```

---

### 6. Get Job Details
- **Method:** `GET`
- **URL:** `/api/v1/jobs/{job_id}`
- **Auth Required:** Optional
- **Purpose:** Retrieve full details for a single job listing.
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Job details retrieved",
  "data": {
    "id": "uuid",
    "title": "Software Engineering Intern",
    "company": "Acme Corp",
    "location": "Remote",
    "job_type": "internship",
    "salary_range": "Unpaid / Competitive",
    "description": "Full job description text...",
    "required_skills": ["Python", "SQL", "Git"],
    "apply_url": "https://example.com/jobs/123",
    "source_name": "Example API",
    "posted_at": "2026-12-25T08:00:00Z"
  }
}
```

---

### 7. Upload Resume
- **Method:** `POST`
- **URL:** `/api/v1/resume/upload`
- **Auth Required:** Yes (`Bearer JWT`)
- **Purpose:** Upload a PDF resume for parsing and skill extraction.
- **Expected Request Body:** `multipart/form-data` with field `file` (PDF).
- **Expected Response (`201 Created`):**
```json
{
  "success": true,
  "message": "Resume uploaded and queued for parsing",
  "data": {
    "id": "uuid",
    "filename": "alex_resume.pdf",
    "parsed_skills": ["Python", "React", "SQL"],
    "uploaded_at": "2026-12-27T10:00:00Z"
  }
}
```

---

### 8. Recommendations

`GET /api/v1/matching/recommended?page=1&limit=12` accepts a positive page and a limit of 1–50. The existing `/matching/recommendations` alias returns the same result. The response envelope contains `data.items`, `page`, `limit`, `total` and `total_pages`. Each item includes the job fields, `match_score` on a 0–100 scale, `match_category`, `reasons` and a `breakdown` with per-criterion availability, points and applicable weight.

Only active, unexpired jobs without a swipe from the current user are ranked. Skills, experience, preferred roles and location contribute up to 45, 20, 15 and 10 points respectively. Education can contribute 10 points when requirements exist. The current jobs schema has no education requirement field. The score divides earned points by the available weight once. With no evidence the API returns zero and the category `Not scored`.

### 9. Swipes

`POST /api/v1/swipes` accepts `{"job_id":"uuid","direction":"right"}` for a like or `left` for a pass. The 201 response includes `data.swipe_id`, `job_id` and `direction`. Repeating a decision preserves the record. Changing direction updates it and moves it to the end of history. Saving an application is a separate action.

`GET /api/v1/swipes` returns `data.items` in chronological order. `GET /api/v1/swipes/summary` returns `like_count`, `pass_count` and `total_count`. `DELETE /api/v1/swipes/{job_id}` undoes the caller’s decision. An absent decision returns null identifiers and direction.

### 10. Applications

`POST /api/v1/applications` accepts a job UUID in `job_id`, optional `notes` and optional `status` defaulting to `saved`. A duplicate returns 409. Both creation endpoints return 404 for a missing job and 422 for an inactive or expired job.

`GET /api/v1/applications` returns `data.items`, `status_counts` and `total`. Each item includes the application ID, nested job, status, notes, timestamps and the score calculated when saved, if available. `PATCH /api/v1/applications/{application_id}` accepts a status, notes or both. Valid statuses are `saved`, `applied`, `interviewing`, `offer` and `rejected`. Notes support up to 5,000 characters and null clears them. A missing or foreign application returns 404.
