# SwipeHire API Contracts (v1)

Base URL (local development): `http://localhost:8000/api/v1`

Interactive OpenAPI/Swagger UI: `http://localhost:8000/docs`

> **Status:** Auth, Profile, Resume (PyMuPDF + rule-based extraction; `extraction_method: "rule_based"`, `is_ai_extracted: false`), and Jobs (`GET /jobs`, `GET /jobs/filters`, `GET /jobs/sources`, admin-only `GET /jobs/sources/diagnostics`, admin-only `POST /jobs/import`, `GET /jobs/{job_id}`) are implemented. `matching/recommendations`, `swipes`, and `applications` enforce JWT authentication and return `501 Not Implemented` until their milestones are built.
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

### 8. Get Recommended Jobs
- **Method:** `GET`
- **URL:** `/api/v1/matching/recommendations`
- **Auth Required:** Yes (`Bearer JWT`)
- **Purpose:** Return ranked job recommendations tailored to the user's resume and profile preferences, excluding already-swiped jobs.
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Recommendations fetched successfully",
  "data": [
    {
      "job_id": "uuid",
      "title": "Junior Backend Developer",
      "company": "Nova Tech",
      "location": "Remote",
      "match_score": 0.87,
      "matched_skills": ["Python", "FastAPI", "PostgreSQL"],
      "missing_skills": ["Docker"],
      "apply_url": "https://example.com/jobs/456"
    }
  ]
}
```

---

### 9. Record Swipe Action
- **Method:** `POST`
- **URL:** `/api/v1/swipes`
- **Auth Required:** Yes (`Bearer JWT`)
- **Purpose:** Record a user's swipe decision (`right` = interested, `left` = reject) on a job. A `right` swipe can automatically create a `saved` application record.
- **Expected Request Body:**
```json
{
  "job_id": "uuid",
  "direction": "right"
}
```
- **Expected Response (`201 Created`):**
```json
{
  "success": true,
  "message": "Swipe recorded",
  "data": {
    "id": "uuid",
    "job_id": "uuid",
    "direction": "right",
    "application_id": "uuid",
    "created_at": "2026-12-27T10:05:00Z"
  }
}
```

---

### 10. List Applications
- **Method:** `GET`
- **URL:** `/api/v1/applications`
- **Auth Required:** Yes (`Bearer JWT`)
- **Purpose:** Retrieve the authenticated user's tracked job applications (optionally filtered by `status`).
- **Expected Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Applications fetched successfully",
  "data": [
    {
      "id": "uuid",
      "job_id": "uuid",
      "job_title": "Junior Backend Developer",
      "company": "Nova Tech",
      "status": "saved",
      "match_score": 0.87,
      "apply_url": "https://example.com/jobs/456",
      "notes": "",
      "updated_at": "2026-12-27T10:05:00Z"
    }
  ]
}
```
