# CareerConnect AI — Database Schema

CareerConnect AI uses SQLAlchemy 2.x ORM (`backend/app/models/`) with SQLite for local development and PostgreSQL (`DATABASE_URL=postgresql+psycopg://...`) for production.

## Tables & Relationships

1. **`users`** (`User`)
   - `id` (PK), `email` (unique, indexed), `full_name`, `hashed_password` (bcrypt), `is_active`, `ai_processing_consent`, `ai_consent_updated_at`, `created_at`, `updated_at`
   - 1:1 -> `student_profiles`, 1:N -> `saved_jobs`, `applications`, `resume_files`, `resume_analyses`, `skill_gap_reports`, `chat_history`

2. **`student_profiles`** (`StudentProfile`)
   - `id` (PK), `user_id` (FK -> `users.id`, unique, indexed)
   - Personal: `full_name`, `email`, `country`, `state`, `city`
   - Academic: `college_name`, `degree`, `branch` (indexed), `current_semester`, `graduation_year`, `cgpa_or_percentage`
   - Experience & Prefs: `experience_level`, `years_of_experience`, `work_authorization`, `career_preferences` (JSON), `bio`
   - 1:N -> `skills`

3. **`skills`** (`Skill`)
   - `id` (PK), `profile_id` (FK -> `student_profiles.id`), `category` (indexed), `name` (indexed), `proficiency`, `created_at`

4. **`jobs`** (`Job`)
   - `id` (PK), `external_id` (indexed), `source_name` (indexed), `source_job_hash` (unique SHA-256 index for deduplication)
   - Core fields: `title`, `company_name`, `description`, `description_plain`, `country`, `city`, `location_raw`, `work_mode`, `employment_type`, `category`
   - Extracted requirements: `required_skills` (JSON), `preferred_skills` (JSON), `degree_requirements`, `branch_requirements` (JSON), `experience_requirements`
   - Optional source-provided metadata: `salary_display`, `salary_min`, `salary_max`, `salary_currency`, `application_deadline`, `publication_date`, `original_url`, `is_active`, `last_verified_at`

5. **`companies`** (`Company`)
   - Reference employer directory (separate from live job vacancies): `id`, `name`, `slug`, `industry`, `headquarters_country`, `regions_hiring` (JSON), `official_careers_url`, `ats_provider`, `ats_board_token`, `relevant_branches` (JSON), `relevant_roles` (JSON), `common_skills` (JSON), `description`

6. **`saved_jobs`** (`SavedJob`)
   - `id` (PK), `user_id` (FK -> `users.id`), `job_id` (FK -> `jobs.id`), `notes`, `created_at`
   - Unique constraint: `(user_id, job_id)`

7. **`applications`** (`Application`)
   - `id` (PK), `user_id` (FK -> `users.id`), `job_id` (FK -> `jobs.id`, nullable), `company_name`, `job_role`, `job_link`, `status` (indexed), `application_date`, `interview_date`, `personal_notes`, `created_at`, `updated_at`

8. **`resume_files`** (`ResumeFile`)
   - `id` (PK), `user_id` (FK -> `users.id`), `original_filename`, `stored_filename` (unique UUID), `file_path`, `file_type`, `file_size_bytes`, `extracted_text`, `parse_status`, `parse_error`, `ai_consent_granted`, `ai_consent_at`, `created_at`

9. **`resume_analyses`** (`ResumeAnalysis`)
   - `id` (PK), `user_id` (FK), `resume_id` (FK -> `resume_files.id`), `job_id` (FK -> `jobs.id`, nullable), `analysis_type` (`general` | `shortlist_gap`), `job_title_context`, `overall_score`, `section_presence` (JSON), `strengths`, `weaknesses`, `missing_sections`, `skill_recommendations`, `improvement_suggestions`, `project_recommendations`, `improved_summary_suggestion`, `shortlist_report` (JSON), `ai_provider_used`, `created_at`

10. **`skill_gap_reports`** (`SkillGapReport`)
    - `id` (PK), `user_id` (FK), `target_role`, `jobs_analyzed_count`, `possessed_skills`, `missing_technical_skills`, `missing_tools`, `missing_frameworks`, `recommended_languages`, `learning_priorities`, `roadmap_7_day`, `roadmap_30_day`, `roadmap_60_day`, `roadmap_90_day`, `recommended_projects`, `learning_resources`, `ai_provider_used`, `created_at`

11. **`chat_history`** (`ChatHistory`)
    - `id` (PK), `user_id` (FK), `session_id` (indexed), `role` (`user` | `assistant`), `content`, `context_metadata` (JSON), `created_at`

## Migrating from SQLite to PostgreSQL in Production

1. Install PostgreSQL driver in production: `pip install psycopg[binary]` (or add `psycopg[binary]` to `requirements.txt`).
2. Provision a managed PostgreSQL database (Render PostgreSQL, Neon, Supabase, or RDS).
3. Set `DATABASE_URL=postgresql+psycopg://<user>:<password>@<host>:5432/<dbname>?sslmode=require`.
4. On FastAPI startup, `init_db()` runs `Base.metadata.create_all(bind=engine)` and seeds the `companies` directory automatically.
