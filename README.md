# agent-context-packer — Portable Repo Context Bundles for AI Coding Agents (AGENTS.md, LLM Context)

**Pack any repository into one portable Markdown context bundle — summary, file map, key configs, entry points, token estimate — with secrets excluded by denylist, so context moves between coding agents unchanged.**

Every coding agent wants context its own way: `AGENTS.md` here, `CLAUDE.md` there, a rules file somewhere else. Switch tools and you re-explain the repo from zero — or worse, paste files by hand and leak a `.env`. `agent-context-packer` generates one honest, shareable bundle from the repo itself: what files exist, what matters, how big it is in tokens, and what was deliberately left out.

## Features

- **File map** — every file with line count and per-file token estimate, ignored dirs (`node_modules`, `.git`, `dist`, venvs…) skipped
- **Key-config summary** — `package.json` parsed (name, version, scripts, dependencies); `pyproject.toml`, `Cargo.toml`, `go.mod`, `AGENTS.md`, `CLAUDE.md`, `README.md`, Dockerfile and friends detected with heading outlines
- **Entry-point detection** — `main.py`, `index.ts`, `app.py`, `server.py`, `main.go`, `main.rs` and similar surfaced up front
- **Token estimate** — total bundle size in approximate LLM tokens (~4 chars/token), so you know what fits a context window before you paste
- **Secrets excluded by denylist** — `.env*`, `*.pem`, `*.key`, `id_rsa*`, `credentials*`, `*secret*`, `.netrc`, `.npmrc` and more are listed as excluded and **never rendered**, even with `--include-contents`
- **Optional full contents** — `--include-contents` embeds text files for a complete hand-off bundle; default is the lightweight map
- **Markdown or JSON** — human/agent-readable bundle by default, `--json` for tooling
- **Zero dependencies, no API keys, no network** — Python 3.9+ standard library only

## Quickstart

```bash
git clone https://github.com/armanahmed3/agent-context-packer
cd agent-context-packer

# Pack the bundled sample repo to stdout
python3 agent_context_packer.py fixtures/sample-repo

# Pack your own repo into a bundle file
python3 agent_context_packer.py ~/code/my-project -o context-bundle.md

# Full hand-off bundle with file contents embedded
python3 agent_context_packer.py ~/code/my-project --include-contents -o bundle.md

# Run the tests (8 tests)
python3 -m unittest -v
```

## Example output

```markdown
# Agent Context Bundle — sample-repo

- Files: 3
- Estimated tokens (text files): ~140
- Entry points: src/main.py
- Excluded secret-like files: 1 (.env)

## Key configs
- `package.json`: {"name": "sample-clinic-api", "version": "0.1.0",
  "scripts": ["start", "test"], "dependencies": []}

## File map
| File | Lines | ~Tokens |
|---|---:|---:|
| `README.md` | 11 | 44 |
| `src/main.py` | 12 | 63 |
```

## How it works / architecture

1. **Walk** — recursively list files, skipping build/vendor/VCS directories.
2. **Denylist first** — secret-like filenames are recorded as excluded before any content is read, so their contents can never reach the bundle.
3. **Summarise** — text files get line/token counts; docs contribute heading outlines; `package.json` is parsed into scripts/dependencies; entry points are detected by convention.
4. **Render** — one Markdown bundle (or JSON) with working notes for the next agent: read entry points first, run tests before/after, never commit secrets.

## Limitations (honest)

- Token counts are estimates (~4 chars/token), not a specific model's tokenizer.
- The denylist is filename-based; a secret pasted inside a normal source file will not be caught. Review the bundle before sharing it outside your team.

## Roadmap

- `.gitignore`-aware walking
- Per-language symbol outline (functions/classes) without a parser dependency
- Diff mode: what changed in the bundle since the last pack
- Tokenizer-accurate counts as an optional extra

## GitHub topics to set

`ai-coding-agent` `coding-agent` `agents-md` `llm-context` `context-engineering` `ai-agent` `developer-tools` `python` `cli` `automation` `llm` `devtools`

## Author

Built by **Arman Ahmed** (Karachi, Pakistan) — AI engineering: AI receptionists, chatbots, voice agents, MCP tooling and automation for clinics and service businesses. Open to remote AI roles and client projects: https://github.com/armanahmed3

## License

MIT — see [LICENSE](LICENSE).
