# Claude Code and cloud deployment

## Claude Code agents and skills

Open this repository in Claude Code locally or start a Claude Code on the web session with the GitHub repository connected. Review the repository instructions before granting access. Cloud sessions need an eligible Claude account and GitHub access.

The project includes:

- `CLAUDE.md` for project conventions and safety rules.
- `.claude/agents/job-researcher.md` for comparing supplied postings with documented experience.
- `.claude/agents/interview-coach.md` for interview preparation.
- `.claude/skills/job-match/SKILL.md`, `interview-prep` and `application-review` for repeatable workflows.

Ask Claude to use the job-researcher with a supplied posting and an anonymized resume. Invoke a skill with `/job-match`, `/interview-prep` or `/application-review` and provide the relevant text. Ask it to run `pytest -q` after code changes. Claude Code cloud sessions run development tasks in a remote environment. They do not host the running dashboard.

Official references: [cloud sessions](https://code.claude.com/docs/en/claude-code-on-the-web), [agents](https://code.claude.com/docs/en/sub-agents), [skills](https://code.claude.com/docs/en/skills).

## Host the dashboard on Render

The included `render.yaml` provisions a Docker web service and a persistent disk. The starter plan and disk incur charges. Review pricing and choose a plan before creating resources.

1. In Render, create a Blueprint from your GitHub repository and review the proposed resources.
2. Set `PUBLIC_ORIGIN` to the exact HTTPS origin of the service, such as `https://your-service.onrender.com`, without a path or trailing slash. If the final hostname differs, update the variable and redeploy. Cloud startup intentionally fails until it is set.
3. Render generates `CLOUD_PASSWORD`. Retrieve it securely from the service environment settings. The username defaults to `owner`. Rotate the password in Render if needed.
4. Deploy. Check `/health`, then open the HTTPS URL and sign in using the browser's Basic Auth prompt.
5. Add a test application, redeploy, and confirm it remains. The disk is mounted at `/data` and SQLite uses `/data/jobhunt.sqlite3`.
6. Configure regular backups and test restoration. Keep exports and the database private.

Render persistent disks require a paid service and are attached to one instance. Keep this SQLite deployment at one instance. For multiple users or replicas, migrate to a managed database and implement per-user authorization. Use HTTPS and a strong unique password. Do not put credentials in Git.

## Other cloud hosts

Build the Docker image with `docker build -t job-hunt-workspace .`. Provide a persistent volume at `/data`, set `CLOUD_MODE=true`, `CLOUD_USERNAME`, `CLOUD_PASSWORD` (16 or more characters) and `PUBLIC_ORIGIN` to the exact HTTPS origin. Terminate TLS at the hosting edge and restrict access to the service. The container drops root privileges after preparing the data directory.

## Optional AI

The hosted app works without an LLM. To enable AI prep, set `LLM_WORKBENCH_URL` and `LLM_MODEL` to a workbench reachable over a protected network. The AI prep action sends the role title and skills to that service. Do not expose the unauthenticated workbench publicly. Check provider privacy terms before forwarding data.
