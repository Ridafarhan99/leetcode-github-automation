# LeetCode → GitHub Automation --- Project Handoff

**Last updated:** 20 December 2026\
**Project root:**
`C:\Development\leetcode-automation\leetcode-github-automation`

This document is a handoff for Claude Code in the user's local VS Code
workspace. Treat the requirements below as project constraints. First
inspect the actual workspace and reconcile it with this document; do not
blindly overwrite files.

## 1. Project objective

Build a fully automated LeetCode-to-GitHub system. The user submits
solutions on LeetCode from any device. A cloud workflow periodically
detects accepted submissions, retrieves their source code, generates an
AI explanation, and publishes the code and explanation together to a
separate public GitHub repository.

The user's computer must not need to be running after cloud deployment.

### Intended workflow

1.  Run on a schedule in GitHub Actions.
2.  Retrieve recent LeetCode accepted-submission metadata.
3.  Retrieve each submission's source code and verify its status is
    explicitly `Accepted`.
4.  Identify the programming language.
5.  Check persistent state using the submission ID.
6.  Generate an explanation containing approach, algorithm steps, data
    structures, time complexity, and space complexity.
7.  Publish a language-appropriate solution file to the solutions
    repository.
8.  Mark the submission completed only after GitHub confirms the publish
    succeeded.

If language detection, AI generation, or GitHub publishing fails, do not
publish incomplete output and do not mark the submission completed.
Leave it retryable for a later run.

## 2. Hard requirements

### Free and cloud-based

-   The complete project must be usable for free.
-   No credit card, paid subscription, or paid hosting.
-   GitHub Actions is the intended scheduler.
-   Target frequency: 2--4 runs daily; current plan is 4 scheduled runs
    per day.
-   It must run in the cloud when the user's PC is switched off.
-   Gemini was considered for AI explanations because a free tier may be
    available, but free quotas/availability can change. Keep the AI
    provider replaceable and handle quota errors.

### Public repositories

Two public repositories are intentional:

1.  `leetcode-github-automation` --- automation source.
2.  `leetcode-solutions` --- published solutions.

Credentials must never be committed. Local secrets belong in `.env`
(gitignored); cloud secrets belong in GitHub Actions Secrets.

Planned secret names: - `LEETCODE_SESSION` - `GITHUB_SOLUTIONS_TOKEN`
--- preferably a fine-grained token restricted to the solutions
repository with minimum required permissions. - `GEMINI_API_KEY` -
`LEETCODE_CSRF_TOKEN` --- optional if the final LeetCode client requires
it.

`LEETCODE_USERNAME` is configured locally; it is not a secret, but can
be configured as an Actions variable or secret.

Never ask the user to paste session cookies, tokens, authorization
headers, `.env` contents, or full HAR exports into chat. Never print
secrets in logs. `.env.example` must contain placeholders only.

### Accepted-only publishing

-   Publish only when the status is explicitly `Accepted`.
-   Missing, unknown, ambiguous, or failed status must fail closed.
-   Never publish Wrong Answer, Runtime Error, Time Limit Exceeded,
    Compile Error, or other non-Accepted attempts.
-   The current `recentAcSubmissionList` GraphQL query returns accepted
    submissions only; it does not list all attempts. Do not claim that
    the current project detects all failed attempts.
-   Keep checking `statusDisplay == "Accepted"` in submission details as
    a second safety check.
-   A problem can have multiple accepted submissions, including
    different languages or approaches. Submission ID---not title or
    slug---is the unique identity.
-   Preserve distinct accepted solutions/variants, especially when
    complexity or approach differs.
-   Never overwrite a different historical accepted submission
    automatically. Exact duplicate code may be skipped, but duplicate
    detection must not discard genuinely different solutions.
-   AI explanation must be included with the code in the same published
    solution file.
-   If AI generation fails or quota is exhausted, leave the submission
    pending. Never publish code without its required explanation.

### Languages

The goal is support for major LeetCode languages. Language metadata has
not yet been successfully retrieved by the current GraphQL queries.

Do not rely on simplistic source-code keyword matching as a production
solution. Languages share syntax and LeetCode templates vary. Prefer
authoritative LeetCode metadata. If a fallback detector is needed, make
it conservative, tested, and return `None`/unknown when uncertain.

Do not blindly add guessed GraphQL fields. Adding `lang` to the
currently working `submissionDetails` query caused HTTP 400 and was
reverted.

## 3. Technology choices

  Area                      Technology
  ------------------------- -----------------------------------------------
  Language                  Python
  Cloud scheduler           GitHub Actions
  LeetCode integration      LeetCode GraphQL / authenticated endpoints
  Local development state   SQLite
  AI explanations           Gemini API, subject to free-tier availability
  GitHub publishing         GitHub API or Git operations
  Tests                     pytest
  Local configuration       python-dotenv and `.env`
  Cloud secrets             GitHub Actions Secrets

The user is an experienced full-stack developer (React, Next.js,
Node.js, Express) learning Python for this project. Explain Python
concepts briefly by analogy to JavaScript/Node.js when useful.

### Critical persistence issue for cloud deployment

The local SQLite database does not automatically persist between GitHub
Actions runs because hosted runners are ephemeral. Before deployment,
implement a reliable, free persistence mechanism for submission state.
Evaluate a repository-backed state file or another suitable free
approach and explain trade-offs. Do not assume GitHub Actions cache is a
guaranteed durable database.

## 4. Local environment and structure

Project root:

`C:\Development\leetcode-automation\leetcode-github-automation`

-   Windows + PowerShell
-   Python `3.13.14`
-   Git `2.52.0.windows.1`
-   Virtual environment `.venv`
-   Run Python commands from the project root.

Setup:

``` powershell
cd C:\Development\leetcode-automation\leetcode-github-automation
.\.venv\Scripts\Activate.ps1
```

Use package imports:

``` python
from src.leetcode_sync.config.settings import ...
```

Current known structure:

``` text
leetcode-github-automation/
├── src/
│   └── leetcode_sync/
│       ├── __init__.py
│       ├── main.py
│       ├── config/
│       │   ├── __init__.py
│       │   └── settings.py
│       ├── leetcode/
│       │   ├── __init__.py
│       │   └── client.py
│       ├── ai/
│       │   ├── __init__.py
│       │   └── client.py
│       ├── github/
│       │   ├── __init__.py
│       │   └── client.py
│       ├── services/
│       │   ├── __init__.py
│       │   └── submission_processor.py
│       └── database/
│           ├── __init__.py
│           └── state_store.py
├── tests/
│   └── test_smoke.py
├── .env.example
├── .gitignore
├── requirements.txt
└── requirements-dev.txt
```

`src/leetcode_sync/services/language_detector.py` was proposed as the
next file, but the user has not confirmed creating it. Do not assume it
exists.

Dependencies currently listed:

`requirements.txt`:

``` text
requests
python-dotenv
```

`requirements-dev.txt`:

``` text
-r requirements.txt
pytest
```

## 5. Current implementation

### `config/settings.py`

Loads `.env` using `python-dotenv` and reads `LEETCODE_USERNAME`,
`LEETCODE_SESSION`, and `LEETCODE_CSRF_TOKEN`. `BASE_URL` is
`https://leetcode.com/graphql`.

Do not inspect or expose secret values in the handoff, logs, or chat.

### `leetcode/client.py`

`LeetCodeClient` currently: - Creates a `requests.Session`. - Sets
`LEETCODE_SESSION` and `csrftoken` cookies for `leetcode.com`. - Adds
`Referer`, `Origin`, `User-Agent`, and `X-Csrftoken` headers. -
Implements `get_recent_accepted_submissions(username, limit=5)`. -
Implements `get_submission_details(submission_id)`. - Implements
`get_submissions(offset=0, limit=20)` for `/api/submissions/`, but
Python requests currently gets HTTP 403 from Cloudflare. - Implements
`check_login()`.

Working recent-accepted GraphQL query:

``` graphql
query recentAcSubmissionList(
    $username: String!,
    $limit: Int!
) {
    recentAcSubmissionList(
        username: $username,
        limit: $limit
    ) {
        id
        title
        titleSlug
        timestamp
    }
}
```

Verified fields returned: `id`, `title`, `titleSlug`, `timestamp`. There
is no language field in the current query response.

Working details GraphQL query:

``` graphql
query submissionDetails($submissionId: Int!) {
    submissionDetails(submissionId: $submissionId) {
        code
        runtime
        memory
        statusDisplay
    }
}
```

Verified fields returned: `code`, `runtime`, `memory`, `statusDisplay`.

An experiment adding `lang` to `submissionDetails` caused HTTP 400. The
original query was restored and successfully retested. Do not repeat
that guessed-field change.

#### LeetCode API findings and risk

-   `recentAcSubmissionList` GraphQL works and returns recent accepted
    submission metadata.
-   Authenticated `submissionDetails` GraphQL works and returns source
    code.
-   `get_submission_details('2217885318')` returns the Python Sort
    Colors code and `statusDisplay: Accepted`.
-   Python requests to `/api/submissions/?offset=0&limit=20` returned
    HTTP 403 from Cloudflare despite cookies and browser-like headers.
-   The user opened the same REST endpoint in Chrome while logged in and
    saw JSON containing fields including submission ID, question ID,
    language/language name, timestamp, status/status display, title,
    title slug, code, runtime, and memory.
-   The user tried `offset=20` in Chrome and confirmed different IDs
    were returned, so browser pagination works.
-   Community implementations suggest cookies, CSRF header, Origin,
    Referer, and User-Agent may be needed, but Cloudflare may still
    block Python or hosted runners.
-   LeetCode has no stable documented public API for this use case.
    Internal endpoints and GraphQL schemas can change.
-   Browser success does not guarantee local Python or GitHub Actions
    success.
-   Do not treat an API error as an empty submission list. Distinguish
    API failure from no new submissions.
-   Add timeouts, safe retry/error handling, session-expiry detection,
    and secret-safe logs.

### `services/submission_processor.py`

Current implementation:

``` python
from src.leetcode_sync.leetcode.client import LeetCodeClient
from src.leetcode_sync.database.state_store import StateStore


class SubmissionProcessor:

    def __init__(self):
        self.leetcode_client = LeetCodeClient()
        self.state_store = StateStore()

    def get_latest_accepted_submissions(self, username, limit=5):

        submissions = self.leetcode_client.get_recent_accepted_submissions(
            username=username, limit=limit
        )

        processed_submissions = []

        for submission in submissions:

            submission_id = submission["id"]

            # Skip submissions already completed
            if self.state_store.is_processed(submission_id):
                continue

            details = self.leetcode_client.get_submission_details(
                submission_id=submission_id
            )

            if not details:
                continue

            if details.get("statusDisplay") != "Accepted":
                continue

            processed_submission = {
                "submission_id": submission_id,
                "problem_name": submission["title"],
                "problem_slug": submission["titleSlug"],
                "timestamp": submission["timestamp"],
                "status": details["statusDisplay"],
                "code": details["code"],
            }

            # Save as pending before further processing
            self.state_store.save_submission(processed_submission)

            processed_submissions.append(processed_submission)

        return processed_submissions
```

Behavior: - Fetches recent accepted metadata and retrieves code. -
Verifies `statusDisplay == "Accepted"`. - Skips submissions already
marked completed. - Saves newly discovered submissions as pending. -
Returns pending submissions for processing. - `INSERT OR IGNORE`
prevents duplicate database rows. - Pending submissions are
intentionally returned again on later runs until completed. This
supports retries, though future orchestration should avoid redundant
work within one run.

### `database/state_store.py`

Current implementation:

``` python
import sqlite3
from pathlib import Path


class StateStore:

    def __init__(self, db_path="leetcode_sync.db"):
        self.db_path = Path(db_path)
        self.create_table()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def create_table(self):
        with self.get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS submissions (
                    submission_id TEXT PRIMARY KEY,
                    problem_name TEXT NOT NULL,
                    problem_slug TEXT NOT NULL,
                    language TEXT,
                    status TEXT NOT NULL,
                    sync_status TEXT NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def is_processed(self, submission_id):
        with self.get_connection() as connection:
            result = connection.execute(
                """
                SELECT submission_id
                FROM submissions
                WHERE submission_id = ?
                AND sync_status = 'completed'
                """,
                (str(submission_id),)
            ).fetchone()
            return result is not None

    def save_submission(self, submission):
        with self.get_connection() as connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO submissions (
                    submission_id,
                    problem_name,
                    problem_slug,
                    language,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(submission["submission_id"]),
                    submission["problem_name"],
                    submission["problem_slug"],
                    submission.get("language"),
                    submission["status"]
                )
            )

    def mark_completed(self, submission_id):
        with self.get_connection() as connection:
            connection.execute(
                """
                UPDATE submissions
                SET sync_status = 'completed'
                WHERE submission_id = ?
                """,
                (str(submission_id),)
            )

    def get_pending_submissions(self):
        with self.get_connection() as connection:
            cursor = connection.execute(
                """
                SELECT *
                FROM submissions
                WHERE sync_status = 'pending'
                """
            )
            return cursor.fetchall()
```

SQLite columns: `submission_id` primary key, `problem_name`,
`problem_slug`, nullable `language`, `status`, `sync_status` defaulting
to pending, and `created_at`.

### Other files

-   `main.py` initially printed a basic environment-ready message; it is
    not yet the full workflow orchestrator.
-   `ai/client.py` exists, but AI generation is not implemented or
    verified.
-   `github/client.py` exists, but publishing is not implemented or
    verified.
-   `tests/test_smoke.py` exists; comprehensive tests are not yet
    implemented.
-   `.env.example` and `.gitignore` exist. Verify `.gitignore` ignores
    `.env`, `.env.*` except `.env.example`, SQLite DB files, `.venv`,
    and Python cache files.
-   No GitHub Actions workflow has been implemented or deployed.

## 6. Verified database state

A dummy record `TEST123` was inserted and marked completed during
testing. It is not pending.

Five real accepted submissions are currently saved as pending:

  Submission ID   Problem                    State
  --------------- -------------------------- ---------
  `2217885318`    Sort Colors                pending
  `2163511589`    Maximum Product Subarray   pending
  `2162493950`    Majority Element II        pending
  `2160475567`    Majority Element           pending
  `2156206668`    Ransom Note                pending

`2217885318` is the user's Python Sort Colors submission. An older
accepted JavaScript Sort Colors submission had a different ID,
`2164511484`. This is why submission ID must be the unique key.

Do not mark these five real submissions completed: no successful GitHub
publishing has happened yet.

## 7. Current milestone and next task

### Last verified test

The user removed temporary diagnostic print statements from `client.py`
and ran:

``` powershell
python -c "from src.leetcode_sync.leetcode.client import LeetCodeClient; d = LeetCodeClient().get_submission_details('2217885318'); print('Status:', d.get('statusDisplay')); print('Code received:', bool(d.get('code')))"
```

Output:

``` text
Status: Accepted
Code received: True
```

The working client is restored and verified.

### Immediate next task: language metadata / language detection

The next planned task is to determine how to identify the programming
language reliably and then implement it as a separate service.

Proposed path:

`src/leetcode_sync/services/language_detector.py`

The user has not confirmed creating this file yet.

Recommended order: 1. Inspect the current workspace before changes. 2.
Investigate reliable LeetCode language metadata access. Do not guess
GraphQL fields. 3. If no reliable metadata path is available, design a
conservative fallback detector that returns unknown when uncertain. 4.
Add pytest coverage for major LeetCode languages and ambiguous examples.
5. Integrate the detector with `SubmissionProcessor` only after tests
pass. 6. Populate the SQLite `language` field. 7. Verify using actual
submission code, including Sort Colors submission `2217885318`. 8. Then
proceed to AI explanation generation.

Do not jump directly to GitHub publishing or cloud deployment.

### Later milestones

1.  Improve processor/database state transitions and retry behavior.
2.  Implement AI explanation generation and validate structured output.
3.  Keep submissions pending on AI failures/quota exhaustion.
4.  Define a language-specific solution-file layout with code and
    explanation together.
5.  Implement GitHub publishing to `leetcode-solutions`.
6.  Preserve distinct accepted submissions; prevent accidental
    overwrite.
7.  Add tests for accepted-only safety, duplicates, retries, failures,
    and publishing.
8.  Implement the full orchestrator in `main.py`.
9.  Design durable cloud state persistence.
10. Add GitHub Actions schedule (four runs daily).
11. Configure secrets safely.
12. Perform an end-to-end test.

## 8. Collaboration instructions for Claude Code

The user prefers a patient, incremental workflow. Do not dump a large
implementation or make many unrelated changes at once.

-   First inspect the actual files and compare them with this document.
-   Do not modify files during the initial inspection.
-   Report mismatches and current state.
-   Propose one small next step and wait for approval.
-   Work one milestone at a time.
-   Give exact paths and focused changes.
-   Explain the purpose briefly, with React/Node analogies where useful.
-   Run a focused test after each small change.
-   Stop and ask the user to confirm the result before proceeding.
-   Do not rewrite working code unnecessarily.
-   Never ask for secrets or display `.env` contents.
-   Never mark a submission completed before successful publishing.
-   Do not build a naive language detector without tests.
-   Preserve the free-only, cloud-based, accepted-only,
    public-repository, and retry-safe requirements.

### First instruction to Claude Code

Inspect these files without editing them:

-   `src/leetcode_sync/leetcode/client.py`
-   `src/leetcode_sync/services/submission_processor.py`
-   `src/leetcode_sync/database/state_store.py`
-   `src/leetcode_sync/config/settings.py`
-   `.gitignore`

Then report: 1. Whether the local workspace matches this handoff. 2. Any
differences or missing files. 3. The safest next way to retrieve
LeetCode language metadata. 4. A small proposed first step.

Wait for the user's approval before making changes.

## 9. Useful verified commands

Run from the project root with `.venv` active.

### LeetCode source retrieval

``` powershell
python -c "from src.leetcode_sync.leetcode.client import LeetCodeClient; d = LeetCodeClient().get_submission_details('2217885318'); print('Status:', d.get('statusDisplay')); print('Code received:', bool(d.get('code')))"
```

Last verified output:

``` text
Status: Accepted
Code received: True
```

### Processor test

``` powershell
python -c "from src.leetcode_sync.config.settings import LEETCODE_USERNAME; from src.leetcode_sync.services.submission_processor import SubmissionProcessor; p = SubmissionProcessor(); data = p.get_latest_accepted_submissions(LEETCODE_USERNAME, limit=5); print('New submissions:', len(data)); [print(s['problem_name'], '|', s['submission_id']) for s in data]"
```

Previously returned the five pending submissions.

### Pending database rows

``` powershell
python -c "from src.leetcode_sync.database.state_store import StateStore; db = StateStore(); data = db.get_pending_submissions(); print('Pending submissions:', len(data)); [print(row[0], '|', row[1], '|', row[5]) for row in data]"
```

Previously returned five pending rows listed in Section 6.

------------------------------------------------------------------------

**End of project handoff.**
