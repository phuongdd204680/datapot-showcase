# Design System Specification — Datapot Showcase

- **Document ID:** `DS-DATAPOT-SHOWCASE-04`
- **Author Role:** Senior SaaS Product Designer & UX Architect
- **Implementation Stack:** Tailwind CSS + CSS Custom Properties + `shadcn/ui` (Radix UI Primitives) + Lucide Icons
- **Companion Documents:** `docs/UI_UX_SPECIFICATION.md`, `docs/SCREEN_INVENTORY.md`

---

## 1. Visual Philosophy & Anti-Cliché Guardrails

**Datapot Showcase** follows a **high-clarity B2B SaaS aesthetic** tailored for analytics practitioners, enterprise L&D viewers, and internal moderators:
- **Light-First Crisp Canvas:** Pure white (`#FFFFFF`) content surfaces sit atop a subtle cool-slate workspace background (`#F8FAFC`), separated by `1px` crisp structural borders (`#E2E8F0`) rather than heavy drop shadows.
- **Disciplined Dual-Accent System (Blue + Purple):**
  - **Brand Blue (`#2563EB`)** encodes *primary interactive actions, navigation focus, and analytical structure*.
  - **Accent Purple (`#7C3AED`)** encodes *Simulated AI intelligence and graduate recognition/highlights*.
- **Strict Restraint Rules (What We Never Use):**
  - **No multi-stop hero gradients** or neon glowing cards.
  - **No decorative AI sparkles on every button** (purple AI indicators appear strictly where the Python Simulated AI Engine generates or scores content).
  - **No gratuitous motion:** Transitions are limited to crisp `150ms ease-out` hover/focus states, drawer slides, and skeleton shimmer loaders (`prefers-reduced-motion` respected).
  - **No dead UI chrome:** Zero non-functional notification bells, fake chat widgets, or placeholder settings links.

---

## 2. Color Tokens

All foreground/background pairs satisfy **WCAG 2.1 AA** contrast (`≥ 4.5:1` for body text, `≥ 3:1` for UI controls).

### 2.1 Core Surfaces & Neutrals (Slate Scale)

| Token Name | Tailwind Equivalent | Hex Value | Usage |
| :--- | :--- | :--- | :--- |
| `--bg-canvas` | `bg-slate-50` | `#F8FAFC` | App workspace background behind cards and tables |
| `--bg-surface` | `bg-white` | `#FFFFFF` | Cards, data tables, form panels, dialogs, top navbar |
| `--bg-subtle` | `bg-slate-100` | `#F1F5F9` | Table headers, secondary pill backgrounds, code/raw-notes blocks |
| `--border-default` | `border-slate-200` | `#E2E8F0` | Card borders, table row dividers, input resting borders |
| `--border-strong` | `border-slate-300` | `#CBD5E1` | Hover input borders, emphasized dividers |
| `--text-primary` | `text-slate-900` | `#0F172A` | Page titles, card headings, table primary values |
| `--text-secondary` | `text-slate-700` | `#334155` | Body copy, case-study paragraphs, form labels |
| `--text-muted` | `text-slate-500` | `#64748B` | Timestamps, helper captions, empty-state subtitles |

### 2.2 Brand & Accent Tokens (Blue & Purple)

| Token Name | Tailwind Equivalent | Hex Value | Usage |
| :--- | :--- | :--- | :--- |
| `--brand-blue-600` | `bg-blue-600` / `text-blue-600` | `#2563EB` | Primary CTA buttons, active tab indicator, focus rings, links |
| `--brand-blue-700` | `hover:bg-blue-700` | `#1D4ED8` | Primary button hover / active state |
| `--brand-blue-50` | `bg-blue-50` | `#EFF6FF` | Selected list item tint, informational callouts, active filter pills |
| `--brand-blue-200` | `border-blue-200` | `#BFDBFE` | Active card selection outline, info banner border |
| `--accent-purple-600` | `bg-violet-600` / `text-violet-600` | `#7C3AED` | `"Run Simulated AI"` CTA, AI Draft status accent, Featured Highlight icon, Digital Badge accent |
| `--accent-purple-700` | `hover:bg-violet-700` | `#6D28D9` | AI action hover state |
| `--accent-purple-50` | `bg-violet-50` | `#F5F3FF` | Simulated AI summary container, Featured Highlight ribbon surface |
| `--accent-purple-200` | `border-violet-200` | `#DDD6FE` | AI result card border, Digital Badge card border |

### 2.3 Semantic Governance & Status Tokens

| Semantic Role | Foreground (`Text/Icon`) | Surface (`Background`) | Border | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **Success / Safe** | `#047857` (`emerald-700`) | `#ECFDF5` (`emerald-50`) | `#A7F3D0` (`emerald-200`) | `PUBLISHED`, `APPROVED`, `LOW` Privacy Risk, Verified Consent Receipt |
| **Warning / Attention** | `#B45309` (`amber-700`) | `#FFFBEB` (`amber-50`) | `#FDE68A` (`amber-200`) | `REVISION_REQUESTED`, `PENDING_REVIEW`, `MEDIUM` Risk, `WARNING` finding |
| **Critical / Danger** | `#B91C1C` (`red-700`) | `#FEF2F2` (`red-50`) | `#FECACA` (`red-200`) | `REJECTED`, `HIGH` Privacy Risk, `CRITICAL` unmasked PII span, destructive actions |
| **Info / Corporate** | `#1D4ED8` (`blue-700`) | `#EFF6FF` (`blue-50`) | `#BFDBFE` (`blue-200`) | `CORPORATE` cohort tag, `ANONYMIZED_ORG` notice |

---

## 3. Typography

Optimized for **Vietnamese diacritics** (`ắ, ệ, ộ, ử, ỹ`) mixed with English analytics terminology (`Star Schema`, `DAX`, `Microsoft Fabric`, `Copilot`).

- **Primary Sans Font:** `'Inter'`, `'Plus Jakarta Sans'`, `-apple-system`, `BlinkMacSystemFont`, `'Segoe UI'`, `sans-serif` (loaded with `latin` + `vietnamese` subsets).
- **Monospace Font:** `'JetBrains Mono'`, `'Fira Code'`, `monospace` (used strictly for submission IDs, SHA-256 content hashes, quality numeric scores, and rule codes like `CORP_FINANCE`).

| Type Scale Token | Size / Line-Height | Weight | Tracking | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `Display / Hero` | `30px / 38px` (`text-3xl`) | `700` (Bold) | `-0.02em` | Public Showcase landing headline, Project Detail title |
| `Page Title (H1)` | `24px / 32px` (`text-2xl`) | `600` (SemiBold) | `-0.015em` | Workspace page headers (*Student Dashboard*, *Moderation Queue*) |
| `Section Title (H2)` | `18px / 28px` (`text-lg`) | `600` (SemiBold) | `-0.01em` | Case-study section headings, card group titles |
| `Card Title (H3)` | `16px / 24px` (`text-base`) | `600` (SemiBold) | `0` | Project card titles, dialog headers, sidebar panel headers |
| `Body Default` | `14px / 22px` (`text-sm`) | `400` (Regular) | `0` | Dashboard controls, table cells, form inputs |
| `Prose Reading` | `15px / 26px` (`text-[15px] leading-relaxed`) | `400` (Regular) | `0` | Long-form published case-study reading view |
| `Caption / Meta` | `12px / 16px` (`text-xs`) | `500` (Medium) | `+0.01em` | Badges, timestamps, helper hints, uppercase table column labels |

---

## 4. Spacing, Grid & Border Radius

### 4.1 Spacing System (`4px` Base Unit)
- **Micro spacing:** `4px` (`gap-1`), `8px` (`gap-2`) — icon-to-label gaps, inline chip groups.
- **Component padding:** `12px` (`p-3`) compact table cells, `16px` (`p-4`) dense panels, `20px`–`24px` (`p-5` / `p-6`) standard SaaS cards and modals.
- **Section rhythm:** `24px` (`space-y-6`) between workspace sections; `32px` (`py-8`) top/bottom page padding.

### 4.2 Responsive Layout Containers
- **Public Showcase & Dashboards:** `max-w-7xl` (`1280px`) centered container with `px-4 sm:px-6 lg:px-8`.
- **Focused Form / Reading Width:** `max-w-4xl` (`896px`) for New Project Submission and Case-Study reading column to prevent eye fatigue (`65–75ch` line length).
- **Split Review Workspaces (Student Editor & Admin Inspector):** 12-column responsive grid (`8 cols` main content editor/preview + `4 cols` sticky guardrail/governance sidebar on `lg:` `≥ 1024px`; single stacked column on `< 1024px`).

### 4.3 Border Radius & Elevation
- **Controls (Buttons, Inputs, Selects):** `6px` (`rounded-md`) — crisp enterprise precision.
- **Cards, Tables & Panels:** `10px`–`12px` (`rounded-xl`) with `border border-slate-200` and subtle `shadow-xs` (`0 1px 2px rgba(15, 23, 42, 0.04)`).
- **Dialogs & Drawers:** `12px` (`rounded-xl`) with `shadow-lg` and `bg-slate-950/40` backdrop (no heavy blur).
- **Badges & Filter Pills:** `9999px` (`rounded-full`) for status/category pills; `6px` (`rounded-md`) for technical tool chips (`DAX`, `Star Schema`).

---

## 5. Core Component Specifications (`shadcn/ui` Customized)

### 5.1 Buttons
Height tokens: `sm` (`32px`), `default` (`38px`), `lg` (`42px`). Always include `focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2`.

| Variant | Visual Treatment | Strict Usage Rule |
| :--- | :--- | :--- |
| `Primary` | `bg-blue-600 text-white hover:bg-blue-700` | Single primary action per screen (`Submit New Project`, `Approve & Submit`, `Publish Project`) |
| `AI Accent` | `bg-violet-600 text-white hover:bg-violet-700` | Exclusive to Simulated AI triggers (`Generate Draft with Simulated AI`, `Mask All Sensitive Data`) |
| `Secondary` | `bg-white text-slate-800 border border-slate-300 hover:bg-slate-50` | Secondary workflow steps (`Save Draft`, `Re-Scan & Re-Score`, `Copy Project Link`) |
| `Warning Outline` | `bg-amber-50 text-amber-800 border border-amber-300 hover:bg-amber-100` | `Request Revision` trigger |
| `Destructive` | `bg-red-600 text-white hover:bg-red-700` (or subtle red outline until modal confirm) | `Reject Submission`, `Unpublish / Takedown`, `Delete Draft` |
| `Ghost` | `bg-transparent text-slate-600 hover:bg-slate-100 hover:text-slate-900` | Breadcrumb back links, table row icon actions, filter resets |

### 5.2 Cards
- **KPI Metric Card:** White surface, `1px` `slate-200` border, top label (`12px` muted medium), primary figure (`28px` bold `slate-900`), bottom delta/context line (`12px`), optional semantic left border accent (`border-l-4 border-l-amber-500`) only when highlighting actionable queues.
- **Showcase Project Card (Gallery):** `16:10` sanitized thumbnail container (`bg-slate-100 border-b border-slate-200`, `object-cover`), top-left floating Course Category pill + top-right purple `"Featured"` badge (when highlighted), body with Industry Domain caption, `2-line` clamped title (`hover:text-blue-600`), `2-line` summary, tool chips (max 3 + `+N`), and footer showing Author Display + earned Digital Badge icon.
- **Governance / Consent Receipt Card:** Tinted emerald surface (`bg-emerald-50/60 border-emerald-200`) displaying shield check icon, student name, consent version (`v1`, `v2`), attribution mode, timestamp, and truncated `SHA-256` content hash in monospace.

### 5.3 Forms & Inputs
- Explicit visible `<Label>` above every field (`13px` `font-medium text-slate-800`) + concise helper hint below (`12px text-slate-500`)—never placeholder-only labels.
- Character counter (`e.g., 145 / 1,000`) aligned bottom-right on guided note `<Textarea>` fields.
- Inline field errors render immediately below the input in `text-xs text-red-600` with `border-red-400`, accompanied by `aria-invalid="true"` and `aria-describedby`.
- **Upload & Sample Dropzone:** Dashed `border-2 border-dashed border-slate-300 hover:border-blue-500 rounded-xl p-6` explicitly listing `"PNG, JPG, WEBP ≤ 5 MB · Raw .pbix, .xlsx, .csv blocked"` alongside a built-in `"Or Choose Synthetic Demo Screenshot"` quick-pick strip.

### 5.4 Badges
Standardized compact pills (`px-2.5 py-0.5 text-xs font-medium rounded-full border`) with consistent iconography:

- **Workflow State Badges:**
  - `DRAFT`: Slate (`bg-slate-100 text-slate-700 border-slate-200`)
  - `AI_GENERATED`: Purple (`bg-violet-50 text-violet-700 border-violet-200`)
  - `PENDING_REVIEW`: Blue (`bg-blue-50 text-blue-700 border-blue-200`)
  - `REVISION_REQUESTED`: Amber (`bg-amber-50 text-amber-800 border-amber-200`)
  - `APPROVED`: Teal/Emerald outline (`bg-emerald-50 text-emerald-700 border-emerald-200`)
  - `PUBLISHED`: Solid/Crisp Emerald (`bg-emerald-100 text-emerald-800 border-emerald-300`)
  - `REJECTED`: Red (`bg-red-50 text-red-700 border-red-200`)
  - `UNPUBLISHED`: Muted Slate-Amber (`bg-slate-100 text-slate-600 border-slate-300`)
- **Privacy Risk Badges:** `LOW` (Emerald), `MEDIUM` (Amber), `HIGH` (Red with alert-triangle icon).
- **Course Track Pills:**
  - `Power BI`: Blue tint (`bg-blue-50 text-blue-700`)
  - `Microsoft Fabric`: Indigo/Teal tint (`bg-indigo-50 text-indigo-700`)
  - `AI & Copilot`: Purple tint (`bg-violet-50 text-violet-700`)
  - `Data Analytics`: Slate-Blue tint (`bg-sky-50 text-sky-700`)

### 5.5 Data Tables
- Used in **Student Submission History**, **Admin Moderation Queue**, **Privacy Findings Table**, and **Moderation History**.
- Sticky uppercase header (`bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500 border-b border-slate-200`).
- Row height `52px`, subtle `hover:bg-slate-50/80`, right-aligned explicit action button (`"Inspect"`, `"Edit"`, `"Review"`) so users never have to guess whether rows are clickable.
- Responsive collapse: On `< 768px`, tables smoothly switch or scroll horizontally within a bordered container while keeping primary title, status badge, and action button pinned.

### 5.6 Dialogs & Drawers (`shadcn/ui` Dialog / Sheet)
- **Canvas Image Redaction Modal (`max-w-4xl`):** Interactive screenshot masking workspace with rectangle tool, `"Undo Last Box"`, `"Reset"`, and `"Save Flattened Redacted Image"`.
- **Moderation Decision Dialogs (`max-w-lg`):** Used for `Request Revision`, `Reject Submission`, and `Unpublish Takedown`—enforcing structured `Reason Category` `<Select>` + required feedback `<Textarea>` before enabling the confirmation button.
- **Screenshot Lightbox Dialog (`max-w-5xl`):** Clean full-resolution inspection of sanitized project visuals in Admin Detail and Public Project Detail.

### 5.7 Global Navigation & Demo Persona Switcher
Single unified top header (`h-16 bg-white border-b border-slate-200 sticky top-0 z-40`):
- **Left:** Datapot Showcase brand mark (`Datapot` bold blue-slate wordmark + subtle purple `Showcase` pill) + Primary Workspace Links dynamically highlighted by active route:
  - `Public Showcase` (`/`) — always visible to all personas.
  - `Student Portal` (`/student`) — visible/highlighted for `STUDENT` personas (shows guided prompt if clicked while `PUBLIC`/`ADMIN`).
  - `Admin Moderation` (`/admin`) — visible/highlighted with pending-count badge for `ADMIN` persona.
- **Right — Demo Persona Switcher Pill (`border border-violet-200 bg-violet-50/50 rounded-lg px-3 py-1.5`):**
  - Clearly labeled `"Demo Persona:"` dropdown switching instantaneously between:
    1. `Student: Nguyễn Minh Anh (Open Class)`
    2. `Student: Trần Hoàng Nam (Corporate B2B)`
    3. `Admin: Lê Thu Hà (Moderator)`
    4. `Public Visitor (Unauthenticated)`
  - Changing persona updates the `X-Demo-Persona` context, displays a brief non-intrusive toast (*"Switched to Admin Moderator view"*), and navigates cleanly to the appropriate workspace home if the current route is unauthorized for the newly chosen role (preventing jarring raw `403` dead ends during live demos).
