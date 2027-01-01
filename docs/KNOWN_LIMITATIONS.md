# Known Limitations — Datapot Showcase

This document lists, honestly, what the prototype does **not** do or what has **not** been verified. It is a technical assessment prototype, not a production system.

---

## 1. AI Is Simulated

- There is **no real AI / LLM integration**. No OpenAI, Azure OpenAI, Claude, Gemini, Copilot Studio or other model API is called, and no API keys are required or used.
- "AI" features (title suggestions, case-study draft, social caption, privacy detection, masking, quality score) are produced by a **deterministic, rule- and template-based Python engine** in `backend/app/simulator/` (`engine: "rule-based"`, `version: "1.0"`). Every simulation response carries `"simulation": true`.
- Consequences:
  - Generated prose is largely template framing around the student's own sentences; it is not as fluent or adaptive as LLM output.
  - Identical input always produces identical output (good for demos/tests, unrealistic for real AI).
  - The quality score is a transparent heuristic (word counts, populated sections, screenshots, privacy status), not a judgement of real content quality.

## 2. Privacy Detection Is Rule-Based and Incomplete

- Detection uses regular expressions and a small dictionary (emails, Vietnamese phone formats, ID patterns, API-key/secret labels, company prefixes such as "Công ty TNHH", financial amounts). It **will miss** sensitive data that does not match these patterns (e.g., customer names without a prefix, free-form confidential facts).
- **Screenshots are not analysed automatically.** Image privacy relies on the student manually redacting regions with the in-browser canvas tool before upload, and on admin review.
- Masking replaces detected spans with placeholders; it does not rewrite context that could still identify an organisation.

## 3. Authentication Is a Demo Persona Switcher

- There are **no user accounts or passwords**. The frontend sends an `X-Demo-Persona` header (`public-visitor`, `student-open-01`, `student-corp-01`, `admin-mod-01`) and the backend trusts it after checking it against a fixed registry.
- Anyone who can reach the API can act as any persona. This is acceptable only for a local demo. `DEMO_AUTH_ENABLED=true` is refused when `APP_ENV=production`, but no production authentication (SSO/Entra ID/JWT) is implemented.

## 4. Verification Gaps

| Area | Status |
| :--- | :--- |
| `docker compose up --build` | **Not executed** — Docker is not installed on the development host. Compose file, Dockerfiles, entrypoint and offline `alembic upgrade head --sql` were checked statically only. |
| PostgreSQL 16 runtime | **Not executed** — all automated tests and the live walkthrough ran on SQLite. Alembic migration has only been rendered as SQL offline. |
| Automated browser E2E | **No committed Playwright/Cypress suite.** UI was verified by a manual/agent-driven browser run (earlier session). A fresh browser re-run during final packaging could not be completed (tool quota). |
| Frontend unit tests | None. Frontend is verified by typecheck, lint and production build. |
| Load / performance | Not tested. Any scale figures in design docs are planning assumptions. |
| Accessibility audit | Not performed beyond basic semantic components. |

## 5. Functional Scope Not Implemented

- No email/Teams/Zalo notifications to students or admins.
- No integration with Datapot's real website, LMS, CRM, Microsoft 365, SharePoint or Power Automate.
- Rewards (+100 points, digital badge per course) are recorded in the database only; there is no redemption, no verifiable badge (e.g., Open Badges), and no course-discount mechanism.
- No social-media auto-posting; the generated social caption is display/copy only.
- No analytics on public views/shares.
- No multi-language UI switch (UI mixes Vietnamese and English labels).
- File storage is a local Docker volume; no object storage, CDN or virus scanning.
- No backup, monitoring or alerting setup.

## 6. Data

- All courses, people, companies, projects and screenshots are **synthetic**. Names such as "Công ty TNHH Sao Việt" or "An Phát Logistics" are fictional demo labels.
- The `.env.example` contains only a local development database password intended for the throwaway Docker PostgreSQL container; it is not a real secret and must be changed for any shared deployment.

## 7. Minor Known Issues

- `frontend/next.config.mjs` uses `output: "standalone"` (for the Docker image). Running `next start` locally prints a warning; use `npm run dev` for local development, or `node .next/standalone/server.js`.
- Mixed Vietnamese/English copy across screens.
- A masked company name can leave a generic prefix in generated titles/slugs (e.g., "...cho Công ty TNHH ..." with the proper name removed).
