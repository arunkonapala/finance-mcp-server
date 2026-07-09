"""Finance MCP server — exposes personal-finance tools over the Model Context
Protocol so any MCP client (Claude Desktop, Claude Code, custom agents) can
query accounts, transactions, budgets, bills, portfolio, and goals.

Run standalone:      python server.py          (stdio transport)
Client config:       see README.md
"""

from mcp.server.fastmcp import FastMCP

import finance_tools

mcp = FastMCP("finance")


@mcp.tool()
def get_accounts() -> dict:
    """Get all financial accounts with current balances (checking, savings,
    credit cards, brokerage, retirement) and computed net worth."""
    return finance_tools.get_accounts()


@mcp.tool()
def get_transactions(month: str | None = None, category: str | None = None, limit: int = 50) -> dict:
    """Get individual transactions. Amounts are negative for spending,
    positive for income.

    Args:
        month: Filter to one month, format YYYY-MM. Omit for most recent.
        category: Filter to one spending category, e.g. 'Dining Out'.
        limit: Max transactions to return (default 50).
    """
    return finance_tools.get_transactions(month, category, limit)


@mcp.tool()
def analyze_spending(months: int = 3) -> dict:
    """Aggregated spending by category per month with month-over-month trends
    and top merchants. Use for spending-pattern analysis and budgeting advice.

    Args:
        months: How many recent months to analyze (1-6, default 3).
    """
    return finance_tools.analyze_spending(months)


@mcp.tool()
def get_budgets() -> dict:
    """Monthly budget per category alongside actual spending for the current
    month, with over/under status."""
    return finance_tools.get_budgets()


@mcp.tool()
def get_bills(days_ahead: int = 14) -> dict:
    """Recurring bills with amounts, next due dates, autopay status, and
    which are due soon.

    Args:
        days_ahead: Look-ahead window in days for 'due soon' (default 14).
    """
    return finance_tools.get_bills(days_ahead)


@mcp.tool()
def set_bill_reminder(bill_name: str, days_before: int = 3) -> dict:
    """Set a reminder for a bill a given number of days before it is due.

    Args:
        bill_name: Name of the bill, matching a bill from get_bills.
        days_before: How many days before the due date to remind (default 3).
    """
    return finance_tools.set_bill_reminder(bill_name, days_before)


@mcp.tool()
def get_portfolio() -> dict:
    """Investment portfolio: holdings with cost basis, market value,
    gains/losses, and asset allocation percentages."""
    return finance_tools.get_portfolio()


@mcp.tool()
def get_financial_goals() -> dict:
    """Savings goals with targets, progress, and deadlines, plus the user's
    income and risk profile."""
    return finance_tools.get_financial_goals()


if __name__ == "__main__":
    mcp.run()
