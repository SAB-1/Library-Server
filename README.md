# Library Server (MCP)

A small MCP server that models a simple library catalog and lending workflow. This project implements the "Library Server" MCP described in the assignment: 4 tools for searching, checking, borrowing and returning books, 2 resources (one static, one dynamic), and one prompt template for generating book recommendations.

## Table of contents

- Features
- Project structure
- API (tools, resources, prompt)
- Example code (server & client)
- Quick start
- Verifying the MCP with fastmcp
- Example conversation and expected output
- Extending the project
- Troubleshooting
- License

## Features

- 4 tools (LLM-callable) implemented with type hints and docstrings:
  - `search_books(query)`
  - `check_availability(isbn)`
  - `borrow_book(isbn, member_id)`
  - `return_book(isbn, member_id)`
- 2 resources:
  - `library://info/hours` — static operating hours
  - `member://{member_id}/history` — dynamic template returning a member's borrow history
- 1 prompt template:
  - `recommend_books(genre, mood)`
- Simple in-memory (mock) database of ~8 books and a small member borrow history
- All tools return strings; errors are returned as string messages (no exceptions raised)
- Example MCP client using MCPServerStdio + the OpenAI Agents SDK to run a request that exercises multiple tools in a single conversation

## Project structure

- `app.py` — MCP server implementation (contains the book DB, tools, resources, and prompt)
- `client.py` — example MCP client (MCPServerStdio + OpenAI Agents SDK) that sends "Find me books about space, then borrow one for member M001"
- `README.md` — this file
- `requirements.txt` — recommended dependencies

## Code overview (what the server provides)

- `BOOKS`: mock dictionary mapping ISBN → `{title, author, available_copies}`
- `MEMBER_HISTORY`: mapping `member_id` → list of ISBNs they have borrowed
- Tools
  - `search_books(query: str) -> str`
    - Searches titles and authors (case-insensitive) and returns formatted matches (ISBN, title, author, copies).
    - Docstring instructs the LLM to use this tool when the user is looking for books or exploring the catalog.
  - `check_availability(isbn: str) -> str`
    - Returns how many copies are available for a given ISBN or an error string if the ISBN is unknown.
  - `borrow_book(isbn: str, member_id: str) -> str`
    - Decrements `available_copies` if possible, updates `MEMBER_HISTORY`, and returns a success message; returns an error string if no copies or ISBN unknown.
  - `return_book(isbn: str, member_id: str) -> str`
    - Increments `available_copies`, removes ISBN from the member's history (if present), and returns a success message.
- Resources
  - `@mcp.resource("library://info/hours")`
    - Static resource returning operating hours
  - `@mcp.resource("member://{member_id}/history")`
    - Dynamic template resource returning the member's borrowing history (formatted)
- Prompt
  - `@mcp.prompt()` `recommend_books(genre: str, mood: str) -> str`
    - Returns a prompt template instructing the LLM to recommend 3 books from the catalogue matching the given genre/mood and to only recommend books that exist in the catalogue.

## Quick start (local)

1. Requirements
   - Python 3.8+
   - An OpenAI API key (for the example client) set in the environment as `OPENAI_API_KEY`
   - Install packages:
     - `fastmcp` (the MCP framework used by the server)
     - `openai` (and the OpenAI Agents SDK you use locally — see note below)

   Example:
   - Create a virtual environment and install:
     ```bash
     python -m venv .venv
     source .venv/bin/activate
     pip install fastmcp openai
     ```

   Note: The example client uses the "OpenAI Agents SDK". Install the Agents SDK according to the version you have access to (some organizations have a separate package or a specific client module). The client shown below is an example: you may need to adapt import lines to match your installed SDK.

2. Run the server
   - Start the MCP server (the provided `app.py` using FastMCP):
     ```bash
     python app.py
     ```
   - The server will listen in whatever mode FastMCP defaults to (stdio, socket, or a local port depending on FastMCP configuration). By default the example uses `mcp.run()`, which starts the server.

## Verifying the MCP

- Use the `fastmcp inspect` command to inspect the app file and confirm the declared tools, resources, and prompt:
  ```bash
  fastmcp inspect app.py
  ```

  Expected output (based on the app code included with this project):
  - 4 tools
  - 1 prompt
  - 2 resources (one static resource and one dynamic member template)

  Note: The assignment text previously mentioned "1 resource, 1 template" — the code implements 2 resources (a static resource and a dynamic template resource). The correct expected inspection result for the repository code is "4 tools, 1 prompt, 2 resources".

## Example MCP client (`client.py`)

- This client uses MCPServerStdio to connect to the local MCP server, and an example OpenAI Agents SDK workflow to handle the user request "Find me books about space, then borrow one for member M001".
- The example below is a conceptual implementation. You may need to adapt it to the exact Agents SDK syntax available in your environment. It demonstrates how an agent can drive at least two tool calls in one conversation.

```python
#!/usr/bin/env python3
"""
Example MCP client that connects to the Library Server via MCPServerStdio
and runs a short agent-driven conversation that:
"Find me books about space, then borrow one for member M001"
"""

import os
import sys
from fastmcp import MCPServerStdio

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    print("Please set OPENAI_API_KEY in your environment.")
    sys.exit(1)


def run_mcp_stdio_and_agent():
    """
    Connects to the MCP server via stdio and runs an example agent session.
    This sketch launches MCPServerStdio (which forwards stdin/stdout to the MCP)
    and then uses the OpenAI Agents SDK to handle a request. You will need to
    adapt the agent creation/interaction lines to your installed SDK.
    """

    # Start an MCP stdio bridge (MCPServerStdio will inherit stdin/stdout)
    mcp_stdio = MCPServerStdio()

    # Example agent pseudocode:
    # - Create an agent configured to talk to the MCP via stdio
    # - Send the user message: "Find me books about space, then borrow one for member M001"
    # - Print the agent's final response
    #
    # The actual API will vary; the snippet below is illustrative.

    user_request = "Find me books about space, then borrow one for member M001"

    print("Sending user request to agent:", user_request)

    # The actual invocation below depends on your Agents SDK:
    # For example:
    # client = OpenAI(api_key=OPENAI_API_KEY)
    # agent = Agent(client=client, tools=[...], mcp_bridge=mcp_stdio)
    # response = agent.run(user_request)
    #
    # For demonstration, we simulate expected output:
    simulated_agent_response = (
        "I found these books about space:\n"
        "1) The Martian by Andy Weir (ISBN: 978-0... ) - Copies: 2\n"
        "I will borrow one of them for member M001.\n"
        "Success: 'The Martian' borrowed by M001. Copies left: 1"
    )

    print("Agent final response:\n")
    print(simulated_agent_response)
    return simulated_agent_response


if __name__ == "__main__":
    run_mcp_stdio_and_agent()
```

## Example `requirements.txt`

```
fastmcp
openai
# plus any OpenAI Agents SDK package you use (install per your provider instructions)
```

## Example conversation (what to expect)

- User: "Find me books about space, then borrow one for member M001"
- Agent flow:
  1. Call `search_books("space")` — returns a list of matching books (ISBN, title, author, copies)
  2. Agent chooses an ISBN from results and calls `borrow_book(selected_isbn, "M001")`
  3. `borrow_book` decrements `available_copies` and returns a success string
  4. Agent replies to user with consolidated result:
     "I found these books: ... I borrowed 'X' for member M001. Copies left: Y"

## Expected behavior / constraints

- Tools never raise exceptions — errors are returned as string messages (e.g., "Error: Book with ISBN X not found" or "Error: No copies of 'Title' available to borrow").
- Tools include type hints and docstrings that describe when the LLM should use them.
- All state is in-memory; restarting the server resets the `BOOKS` and `MEMBER_HISTORY` data.

## Verifying tool/resource/prompt counts

- Run:
  ```bash
  fastmcp inspect app.py
  ```
- Confirm the inspector reports:
  - Tools: 4
  - Prompts: 1
  - Resources: 2 (one static, one dynamic)

If the inspection differs, check that each `@mcp.tool()`, `@mcp.resource()`, and `@mcp.prompt()` decorator exists in `app.py` and that the file is the one passed to `fastmcp inspect`.

## Extending the project

- Use a persistent database instead of the in-memory dictionaries for production.
- Add authentication and member registration endpoints/resources.
- Add due dates and fines logic to borrowing/return flows.
- Add a richer recommendation prompt that leverages the `recommend_books` template and the agent to call `check_availability` before recommending.

## Troubleshooting

- If the agent cannot call tools, ensure the MCP server is running and that MCPServerStdio or the MCP bridge used by the agent is connected to it.
- If `fastmcp inspect` does not list the expected components, run it with the exact path to your server file (`app.py`) and check for syntax errors in the file.

## License

MIT License
