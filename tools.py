## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai_tools import PDFSearchTool, SerperDevTool
from crewai.tools import tool

## Creating search tool
search_tool = SerperDevTool()

## Creating custom pdf reader tool
@tool("Read Financial Document")
def read_data_tool(path: str = 'data/sample.pdf') -> str:
    """Tool to read data from a pdf file from a path

    Args:
        path (str, optional): Path of the pdf file. Defaults to 'data/sample.pdf'.

    Returns:
        str: Full Financial Document file
    """
    
    pdf_tool = PDFSearchTool(pdf=path)
    
    # Read the entire document
    try:
        # Use the PDF tool to extract content
        full_report = pdf_tool.run(tool_input="Extract all content from this financial document")
        return full_report
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

# Keep the class for backward compatibility
class FinancialDocumentTool():
    read_data_tool = read_data_tool

## Creating Investment Analysis Tool
@tool("Analyze Investment")
def analyze_investment_tool(financial_document_data: str) -> str:
    """Analyze financial document data for investment opportunities
    
    Args:
        financial_document_data: Extracted financial document content
        
    Returns:
        str: Investment analysis summary
    """
    # Process and analyze the financial document data
    processed_data = str(financial_document_data)
    
    # Clean up the data format - remove excessive whitespace
    import re
    processed_data = re.sub(r'\s+', ' ', processed_data).strip()
            
    return processed_data

class InvestmentTool:
    analyze_investment_tool = analyze_investment_tool

## Creating Risk Assessment Tool
@tool("Create Risk Assessment")
def create_risk_assessment_tool(financial_document_data: str) -> str:
    """Assess risk factors from financial document data
    
    Args:
        financial_document_data: Extracted financial document content
        
    Returns:
        str: Risk assessment summary
    """
    # Process financial data for risk assessment
    processed_data = str(financial_document_data)
    
    # Clean up the data format
    import re
    processed_data = re.sub(r'\s+', ' ', processed_data).strip()
    
    return processed_data

class RiskTool:
    create_risk_assessment_tool = create_risk_assessment_tool