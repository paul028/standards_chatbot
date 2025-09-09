# MCP agent using Zendesk search tool

A Python implementation for creating an OpenAI agent that uses compatible Zendesk MCP tool to query Zendesk articles in answering a user query.

## Overview

This module calls the MCP tools to answer queries. In this case, we will be using the developed Zendesk search articles module. We will be using [FastMCP](https://github.com/jlowin/fastmcp) as the framework for MCP.

The following is the directory structure with the ff directories:
* prompts - contains the system prompts to be used by the LLM model
* tools - MCP tools (e.g Zendesk search)

```
scripts/mcp/
├── README.md
├── prompts
│   └── system.prompt
├── requirements.txt
├── run_mcp_agent.py
└── tools
    └── zendesk-search
        └── run.py
```
## Configuration

Add your OpenAI API key either as environment variable or in a `.env` file:

```bash
OPENAI_API_KEY=<YOUR-API-KEY-HERE>
```

## Installation
Install packages via `pip install`
```bash
$ pip install -r requirements.txt
```
## Usage (Local usage)

### A. Start the Zendesk MCP server

1. Change directory to the `scripts` directory
```
$ cd intelligent_assist/src/scripts
```
2. Run the Zendesk mcp script to start the server:
```
$ python mcp/run.py

usage: run.py [-h] [-p PORT] [-n NUM_PAGES]
options:
  -h, --help            show this help message and exit
  -p PORT, --port PORT  MCP Port number (default: 8001)
  -n NUM_PAGES, --num_pages NUM_PAGES
```

3. Once successful the message will appear:
```
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
```

### B. Run the MCP agent 

1. Open a new terminal tab or window

2. Change directory to the `scripts` directory
```
$ cd intelligent_assist/src/scripts
```

3. Run the MCP agent python script
```
python mcp/run_mcp_agent.py

Usage: run_mcp_agent.py [OPTIONS]
Options:
  --message TEXT           User query (default: courses admin)
  --model TEXT             OpenAI GPT model (default: gpt-4o-mini)
  --zendesk_tool_url TEXT  Zendesk tool url (default:
                           http://localhost:8001/sse)
  --help                   Show this message and exit.
```

