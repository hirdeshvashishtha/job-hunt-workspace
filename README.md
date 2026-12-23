# Job Hunt Workspace

A local-first job search workspace with a browser dashboard and a FastAPI API. Store applications in SQLite, track status changes and follow-ups, compare skills, and prepare for interviews.

## Quick start

Requires Python 3.11+.

```bash
git clone https://github.com/hirdeshvashishtha/job-hunt-workspace.git
cd job-hunt-workspace
python -m venv .venv
source .venv/bin/activate
pip install -e '.[test]'
uvicorn jobhunt.main:app --host 127.0.0.1 --port 8000
```

On Windows activate with `.venv\Scripts\Activate.ps1`. Open http://127.0.0.1:8000 for the dashboard or /docs for the API.

## Claude Code and cloud hosting

This repository includes Claude Code agents and skills, plus a Render Docker Blueprint with persistent SQLite storage and single-owner HTTPS authentication. See the [cloud and Claude guide](docs/claude-and-cloud.md) for setup, costs and limitations. The cloud service has not been provisioned automatically.

The optional [website chatbot](https://github.com/hirdeshvashishtha/local-llm-workbench/blob/main/docs/website-chatbot.md) can be embedded on another site using Ollama, OpenAI or Groq.

## Try a fictional demo

Create a separate sample database. The command refuses to overwrite an existing file.

```bash
python -m jobhunt.seed_demo --db data/demo.sqlite3
JOBHUNT_DB=data/demo.sqlite3 uvicorn jobhunt.main:app --host 127.0.0.1 --port 8000
```

On PowerShell set `$env:JOBHUNT_DB="data/demo.sqlite3"` before starting uvicorn. Open http://127.0.0.1:8000 to explore five fictional applications. Demo data stays separate from the default database.

## Features

- Create and edit applications, record job links, notes, required skills and dates.
- Track stages from lead through offer, rejection or archive, with timestamped status history.
- Search by company or role and filter by status.
- See stage counts, due follow-ups and upcoming interviews.
- Compare explicitly supplied skill lists using case-insensitive exact matches.
- Generate interview practice prompts from the role and skills.
- Export applications to CSV. Spreadsheet formula prefixes are escaped.
- Optionally request AI interview preparation through Local LLM Workbench.

## Optional AI preparation

Run [Local LLM Workbench](https://github.com/hirdeshvashishtha/local-llm-workbench) and Ollama with a downloaded model. Then start this app with the following environment variables set. Use a free port for each service.

```bash
LLM_WORKBENCH_URL=http://127.0.0.1:8001 LLM_MODEL=llama3.2 uvicorn jobhunt.main:app --host 127.0.0.1 --port 8000
```

In PowerShell set each variable with `$env:LLM_WORKBENCH_URL="http://127.0.0.1:8001"` and `$env:LLM_MODEL="llama3.2"` before starting. Run the workbench on port 8001. Clicking AI prep sends the role title and skills to the configured workbench, which forwards them to its configured Ollama server. Review generated content for accuracy. No application is submitted automatically.

## Storage and Docker

The default database is `data/jobhunt.sqlite3`. Set `JOBHUNT_DB` to change the path. Back up the database while the app is stopped.

```bash
docker build -t job-hunt-workspace .
docker run --rm -p 127.0.0.1:8000:8000 -v jobhunt-data:/data job-hunt-workspace
```

## Tests

```bash
pytest -q
```

Tests use temporary SQLite files. GitHub Actions runs the test suite on pushes and pull requests.

## Security and limitations

Local mode has no authentication. Keep it on localhost. For a single-owner cloud deployment, enable CLOUD_MODE and follow the cloud guide. Use HTTPS, backups and a strong password. Multi-user hosting needs a separate authorization design. Application notes and exports may contain personal data. Avoid committing the database or sharing exports publicly. The app does not scrape job boards, send emails or submit applications. Follow-up dates appear on the dashboard and do not trigger notifications.

## License

MIT. See [LICENSE](LICENSE).
