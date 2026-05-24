# Sci-Hub MCP Server

An [MCP](https://modelcontextprotocol.io) server that lets MCP-compatible AI assistants (Claude Desktop, Claude Code, etc.) look up academic papers by DOI/title/keyword and fetch PDFs from Sci-Hub mirrors.

---

## ⚠️ DISCLAIMER — READ BEFORE USE

**This project is provided strictly for academic and educational purposes.**

- This software is a personal research tool. It is **not** a hosted service, not affiliated with Sci-Hub, and not affiliated with any publisher.
- Sci-Hub's legal status varies by jurisdiction. In many countries, downloading copyrighted material without a license is illegal. **You are solely responsible** for ensuring your use of this tool complies with the laws of your country and the terms of any institution or network you operate from.
- The author(s) of this repository **do not host, mirror, or redistribute** any copyrighted content. This code only sends HTTP requests to publicly reachable Sci-Hub mirrors and parses the response — it does not bundle, cache, or republish anything.
- The author(s) **do not endorse copyright infringement** and accept no liability for misuse of this software.
- Where possible, prefer legal alternatives: your university library, [Unpaywall](https://unpaywall.org/), [arXiv](https://arxiv.org/), [bioRxiv](https://www.biorxiv.org/), [PubMed Central](https://www.ncbi.nlm.nih.gov/pmc/), or contacting the corresponding author directly.

**By using this software you accept full responsibility for your actions.** If you do not agree, do not install or run it.

---

## Features

- Look up a paper by DOI → returns title, authors, year, PDF URL
- Look up a paper by title (via CrossRef → DOI → Sci-Hub)
- Search papers by keyword (via CrossRef)
- Download a PDF given its URL
- Fetch metadata for a DOI

All exposed as MCP tools over stdio.

## Requirements

- Python 3.10+
- `requests`, `mcp` (see `requirements.txt`)

## Install

```bash
git clone https://github.com/Comet300/Sci-Hub-MCP-Server.git
cd Sci-Hub-MCP-Server
pip install -r requirements.txt
```

## Use with Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "scihub": {
      "command": "/absolute/path/to/python",
      "args": ["/absolute/path/to/Sci-Hub-MCP-Server/sci_hub_server.py"]
    }
  }
}
```

Use the absolute path to the Python interpreter that has `requests` and `mcp` installed — Claude Desktop doesn't inherit your shell's `PATH`. Restart Claude Desktop fully (Cmd+Q) after editing the config.

## Tools exposed

| Tool | Args | Returns |
|------|------|---------|
| `search_scihub_by_doi` | `doi: str` | `{doi, title, author, year, pdf_url, status}` |
| `search_scihub_by_title` | `title: str` | same shape |
| `search_scihub_by_keyword` | `keyword: str, num_results: int = 10` | list of results |
| `download_scihub_pdf` | `pdf_url: str, output_path: str` | status message |
| `get_paper_metadata` | `doi: str` | metadata dict |

## Notes on mirrors

Sci-Hub mirror domains change often. If lookups stop working, edit the `WORKING_SCIHUB_MIRRORS` list at the top of `sci_hub_search.py`. The code parses the modern Sci-Hub layout (`<meta name="citation_pdf_url">` and `<object data="...">`); if the site layout changes, the regexes in `_fetch_from_scihub_direct` need updating.

## License

MIT — see below. The license applies to the source code in this repository. It does **not** grant you any rights to content retrieved through Sci-Hub.

```
MIT License

Copyright (c) 2026 the contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
