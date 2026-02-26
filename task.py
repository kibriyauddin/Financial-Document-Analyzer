## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier
from tools import search_tool, FinancialDocumentTool

## Creating a task to help solve user's query
analyze_financial_document = Task(
    description=(
        "Analyze the financial document to address the user's query: {query}\n"
        "1. Extract key financial metrics (revenue, profit margins, cash flow, debt levels)\n"
        "2. Identify trends and year-over-year changes\n"
        "3. Assess the company's financial health and performance\n"
        "4. Provide data-driven insights relevant to the user's specific question\n"
        "5. Use the financial document reading tool to access the actual document data\n"
        "6. Base all analysis on factual information from the document"
    ),
    expected_output=(
        "A comprehensive financial analysis report including:\n"
        "- Executive summary addressing the user's query\n"
        "- Key financial metrics with specific numbers from the document\n"
        "- Trend analysis and performance evaluation\n"
        "- Strengths and weaknesses identified\n"
        "- Data-driven conclusions and insights\n"
        "- All claims supported by specific data points from the financial document"
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

## Creating an investment analysis task
investment_analysis = Task(
    description=(
        "Based on the financial document analysis, provide investment recommendations for: {query}\n"
        "1. Evaluate the company's financial position and growth prospects\n"
        "2. Assess valuation metrics and compare to industry benchmarks\n"
        "3. Identify investment opportunities and potential concerns\n"
        "4. Consider market conditions and sector trends\n"
        "5. Provide balanced recommendations with supporting rationale\n"
        "6. Clearly state assumptions and limitations of the analysis"
    ),
    expected_output=(
        "A structured investment analysis including:\n"
        "- Investment thesis with clear rationale\n"
        "- Key financial metrics supporting the recommendation\n"
        "- Valuation assessment\n"
        "- Growth drivers and competitive advantages\n"
        "- Potential risks and concerns\n"
        "- Investment recommendation (buy/hold/sell) with confidence level\n"
        "- Target price or valuation range if applicable"
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

## Creating a risk assessment task
risk_assessment = Task(
    description=(
        "Conduct a comprehensive risk assessment based on the financial document for: {query}\n"
        "1. Identify financial risks (liquidity, solvency, profitability)\n"
        "2. Assess market and industry-specific risks\n"
        "3. Evaluate operational and business model risks\n"
        "4. Analyze debt levels and financial leverage\n"
        "5. Consider macroeconomic and regulatory risks\n"
        "6. Provide risk mitigation recommendations"
    ),
    expected_output=(
        "A detailed risk assessment report including:\n"
        "- Risk category breakdown (financial, market, operational, regulatory)\n"
        "- Specific risk factors identified with severity ratings\n"
        "- Quantitative risk metrics where applicable\n"
        "- Potential impact on financial performance\n"
        "- Risk mitigation strategies and recommendations\n"
        "- Overall risk profile summary\n"
        "- Red flags or areas requiring immediate attention"
    ),
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

    
verification = Task(
    description=(
        "Verify that the uploaded document is a legitimate financial document.\n"
        "1. Check for standard financial document structure and sections\n"
        "2. Identify key financial statements (income statement, balance sheet, cash flow)\n"
        "3. Verify presence of financial metrics and data\n"
        "4. Assess document completeness and authenticity\n"
        "5. Flag any inconsistencies or missing critical information"
    ),
    expected_output=(
        "A verification report including:\n"
        "- Document type identification (10-K, 10-Q, earnings report, etc.)\n"
        "- Confirmation of financial statement presence\n"
        "- List of key sections identified\n"
        "- Data completeness assessment\n"
        "- Any red flags or concerns\n"
        "- Overall verification status (verified/needs review/rejected)"
    ),
    agent=verifier,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False
)