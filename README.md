# API Statusboard

# API Statusboard

A tiny solo project to probe a list of API health endpoints and render a simple statusboard (table, JSON, or HTML).

- Input: JSON config with endpoints
- Output: console table, JSON, or static HTML
- No deps; uses Python standard lib

## Quick start

- Put endpoints into `config.example.json`
- Run: `python3 src/statusboard.py config.example.json --format table`
- Or HTML: `python3 src/statusboard.py config.example.json --format html --output status.html`

## Notes

- This repo is intentionally minimal and not production-grade.
- CI, tests, and examples may be added gradually as the project evolves.

## Configuration
See config.example.json for structure.
