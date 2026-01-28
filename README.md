
# AFIDS Agent (Paper2Agent Compatible)

This agent allows you to reproduce the plots for the AFIDS paper using the `fastmcp` framework, consistent with Paper2Agent tools.

## Prerequisites

I have already set up a Python 3.10 environment in `../.venv` using `uv`.

## Running the Agent

You can start the MCP agent using the provided helper script:

```bash
cd AFIDS_Agent
bash run_agent.sh
```

This will launch the MCP server. You can connect to it using Claude Desktop or other MCP clients.

## Available Tools

-   `analyze_fids`: Runs the full analysis pipeline using the clinical data and MNI data.
    -   Arguments:
        -   `data_dir`: Path to `input_fid_native`
        -   `data_mni_dir`: Path to `input_fid_MNI_linear_combined`
        -   `output_dir`: Path to save plots

## Development

The code is structured as follows:
-   `mcp/afids_agent_mcp.py`: The MCP server definition.
-   `mcp/tools/fids_analysis.py`: The extracted logic from the paper.
