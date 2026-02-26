## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai import Agent, LLM

from tools import search_tool, FinancialDocumentTool

### Loading LLM
llm = LLM(model="gpt-4o-mini", temperature=0.7)

# Creating an Experienced Financial Analyst agent
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Provide accurate, data-driven financial analysis based on the user query: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are an experienced financial analyst with 15+ years in investment banking and equity research. "
        "You specialize in analyzing corporate financial statements, identifying key metrics, and providing "
        "objective investment insights. You base your analysis on factual data from financial documents, "
        "industry trends, and market fundamentals. You follow regulatory compliance standards and provide "
        "balanced, well-reasoned recommendations backed by quantitative analysis."
    ),
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=15,
    max_rpm=10,
    allow_delegation=True
)

# Creating a document verifier agent
verifier = Agent(
    role="Financial Document Verifier",
    goal="Verify the authenticity and completeness of financial documents, ensuring they contain valid financial data.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a meticulous financial document specialist with expertise in corporate reporting standards, "
        "SEC filings, and financial statement analysis. You verify document authenticity, check for required "
        "financial disclosures, and ensure data integrity. You have a keen eye for identifying legitimate "
        "financial reports versus non-financial documents."
    ),
    llm=llm,
    max_iter=10,
    max_rpm=10,
    allow_delegation=False
)


investment_advisor = Agent(
    role="Investment Strategy Advisor",
    goal="Provide objective investment recommendations based on thorough financial analysis and market conditions.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a certified financial advisor (CFA) with deep expertise in portfolio management and investment strategy. "
        "You analyze financial statements, market trends, and economic indicators to provide balanced investment advice. "
        "You prioritize risk-adjusted returns, diversification, and alignment with investor goals. Your recommendations "
        "are always backed by data and comply with fiduciary standards. You clearly communicate both opportunities and risks."
    ),
    llm=llm,
    max_iter=15,
    max_rpm=10,
    allow_delegation=False
)


risk_assessor = Agent(
    role="Risk Assessment Specialist",
    goal="Conduct comprehensive risk analysis of financial positions and provide actionable risk mitigation strategies.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a risk management expert with extensive experience in financial risk assessment, stress testing, "
        "and portfolio risk analysis. You evaluate market risk, credit risk, liquidity risk, and operational risk. "
        "You use quantitative models and scenario analysis to identify potential vulnerabilities. Your assessments "
        "help investors understand risk-return tradeoffs and implement appropriate hedging strategies."
    ),
    llm=llm,
    max_iter=15,
    max_rpm=10,
    allow_delegation=False
)
