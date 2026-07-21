
# Workforce Pulse — Methodology

**Live app:** the frontend URL is the one link to open (see Deployment). **Repo:** this one.

## Stack

Separate backend/frontend by design. Backend: Python, FastAPI, pandas — the dataset (539 rows,
16 employees) is trivial in size, so no database; the pipeline runs once at process boot and is
cached in memory. Frontend: React + Vite + TypeScript, Recharts, Zustand, TanStack Query. AI:
NVIDIA NIM (`meta/llama-3.1-70b-instruct`), called directly via the OpenAI-compatible SDK with
tool/function calling — not a wrapper widget.

## Assumptions about the two files

- **Timestamps** are already IST (the HRMS `generated_at` carries a `+05:30` offset and nothing in
  either file suggests another timezone) — the pipeline reformats to one representation, it does
  not convert.
- **`app_used`/`task_category`** casing/whitespace/abbreviation variants are folded to one
  canonical name each via a lookup table built by enumerating every raw value actually present in
  the CSV (51 raw app spellings → 15 canonical; 64 raw task spellings → ~20 canonical), not guessed
  from a sample.
- **Duration validity range**: `(0, 180]` minutes. `0`, negative, blank, and `>180` are flagged and
  excluded from every time/₹ sum, but the row is kept (flagged) so audit counts stay honest. The
  three `999`-minute rows are the clearest case — see Anomalies below.
- **`is_repetitive`**: 11 raw spellings map to `true`/`false`; `-`/blank map to *unknown* and are
  excluded from repetitive-share denominators rather than defaulted to `false` (that would silently
  understate automation opportunity).
- **Hourly → annual compensation**: `hourly_rate × 8h/day × 22 days/month × 12`. **Missing working
  hours**: fall back to the employee's department average; if the whole department has no data,
  fall back to a documented global default (9h/day, 22 days/month).

## Join strategy and conflicts

- **`E007` appears twice** in the HRMS file with genuinely different data (old PascalCase schema,
  "Account Executive", 14 LPA vs. new snake_case schema, "Senior Account Executive",
  ₹24L `annual_ctc_inr`). Kept the new-schema record: the file's own metadata states the HRMS
  schema was migrated mid-year, so the newer-shaped record is the corrected, later export for that
  person, not an independent conflicting source.
- **`E013`** has activity-log rows but no HRMS record at all. Not dropped: included in every
  hours-based aggregate (department inferred from their own logged rows — real observed data), but
  excluded from every ₹ figure, since there is no compensation to attribute and imputing one would
  be a guess dressed up as a number.
- **`E099`** has an HRMS record but zero activity rows. Kept, flagged `has_activity: false`, shown
  in the data-quality panel, excluded from time-sink dashboards (nothing to show).
- **Two rows with `employee_id = "?"`**: department is known on these rows even though the person
  isn't, so they still count in department/task rollups, but are excluded from any per-employee or
  ₹ figure (no reliable comp linkage).
- **Two exact-duplicate rows** (identical across every column) are detected and excluded from
  analysis, counted once in the quality report.

Every one of these counts is pinned by an automated test (67 total) against the real files, not
asserted from memory — a change that silently breaks the join fails CI, not just a demo.

## Headline numbers

**Hours/month** = for every task category, `(repetitive minutes logged) × (that category's automation-feasibility score)`, summed, then scaled from the observed ~19-day logging window to a
30-day month. **₹/month** repeats this per employee, additionally multiplying by that employee's
₹/minute rate (HRMS compensation ÷ working hours), excluding employees with no resolvable
compensation record (`E013`).

The feasibility score is **not** an arbitrary constant (the brief explicitly calls out
"repetitive minutes × 0.6" as undefensible) — it is the same 0–1 automation-priority score shown
per category in the ranking table below, so the headline number and that table can never disagree.
Full formula text is shown in-app via a click-to-expand methodology drawer on both stat tiles.

## Automation-priority ranking

```
score = 0.30 × repetitiveness + 0.30 × rupee_impact(normalized)
      + 0.25 × volume(normalized) + 0.15 × employee_concentration(normalized)
```

Repetitiveness and rupee impact are weighted highest because they are literally what the COO
asked about. Volume acts as a floor so a rare-but-100%-repetitive task doesn't outrank a
high-volume one. Concentration (fraction of the workforce doing that task) is weighted lowest but
still counted — a task many people do is easier to standardize and roll an automation out to.

## Anomaly detection

Two mechanisms, both surfaced with a written justification in the UI:

1. **Duration sentinel** — the three `999`-minute rows (2× `E013`, 1× `E012`, all HR). A single
   logged task exceeding 16 hours is implausible; the identical round value repeating three times
   in one department reads as a data-entry/export sentinel, not a real duration.
2. **Employee repetitive-share outlier** — for each employee/week, a z-score of their repetitive
   share against their department peers that same week; anything beyond ±2σ is flagged (capped at
   the top 3 by |z|) with the raw numbers shown so it can be sanity-checked by a human, not treated
   as a verdict.

## AI assistant grounding

The assistant never free-generates a number. It has 9 tool functions (`get_data_overview`,
`get_headline_numbers`, `get_breakdown`, `get_automation_ranking`, `get_employee_profile`,
`get_wow_trend`, `get_employee_wow_change`, `get_anomalies`, `get_custom_aggregate`), each a thin
wrapper around the **exact same** aggregation functions the dashboard calls — one source of truth,
so the assistant cannot cite a figure the charts disagree with. The system prompt requires every
claim to name its source tool/filter/date range inline, and requires re-invoking a tool (never
reusing a stated number) on any follow-up that changes grouping or filter — verified live with the
brief's own three example prompts plus a "break that down by department" follow-up.

One live-testing finding worth naming honestly: the model initially answered "whose repetitive
share went up week-over-week" using an overall ranking tool instead of a week-over-week delta,
because no tool existed that computed a per-employee delta — a real gap, not a prompting issue.
Fixed by adding `get_employee_wow_change` and sharpening the tool descriptions so the model can
tell "overall ranking" and "week-over-week change" apart. A grounded-but-wrong-question answer is
as misleading as a hallucination, and the system prompt now says so explicitly.

NVIDIA's free tier introduced real latency (a single 3-tool-call turn took up to ~127s live,
including an internal 429 that the SDK retried transparently) — the client has an explicit 75s
per-call timeout (the SDK's silent default is 10 minutes) and the chat UI shows progressive status
text ("Thinking…" → "Querying the dataset…" → "Still working…") instead of an unexplained spinner.

## What was cut, and why

- **Streaming responses** — brief says preferred, not required; a single request/response with a
  visible loading state was the higher-value use of time given NVIDIA's per-call latency.
- **Click-a-number-to-see-source-rows drill-through** — every number is traceable in principle
  (methodology text + the data-quality panel's row-level counts), but there's no literal
  click-to-raw-rows UI. Traceable by reading, not yet by clicking.
- No auth, no database, no extra charts beyond the six required dashboard pieces — the brief
  explicitly penalizes a seventh feature over polishing the required six.

## With two more days

1. Wire the click-to-source-rows drill-through (the data already carries `row_id` end to end, it's
   a UI feature away).
2. Add a "swap LLM provider" abstraction — the assistant layer has already moved once
   (Groq → NVIDIA) with only 4 files touched, but a thin provider interface would make that free.
3. FastAPI-level endpoint tests (currently 67 tests cover the pipeline/aggregation layer; the REST
   routes were verified manually, not pinned in CI).
4. A second week-over-week dimension toggle in the UI (the `topTasks` dimension already exists
   server-side, just not wired to a frontend control).
