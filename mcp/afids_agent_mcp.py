
from fastmcp import FastMCP
from tools.fids_analysis import run_fids_analysis_tool
try:
    from tools.pdf_reader import read_pdf_text
except ImportError:
    read_pdf_text = None

mcp = FastMCP("AFIDS Agent")

if read_pdf_text:
    @mcp.tool()
    def read_pdf(pdf_path: str) -> str:
        """Read text from a PDF file."""
        return read_pdf_text(pdf_path)

@mcp.tool()
def analyze_fids(data_dir: str, data_mni_dir: str, output_dir: str) -> str:
    """
    Run AFIDS analysis and generate plots.
    
    Args:
        data_dir: Absolute path to the 'input_fid_native' directory.
        data_mni_dir: Absolute path to the 'input_fid_MNI_linear_combined' directory.
        output_dir: Directory where the output plots will be saved.
    """
    return run_fids_analysis_tool(data_dir, data_mni_dir, output_dir)
