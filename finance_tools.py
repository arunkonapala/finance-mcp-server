"""Finance tool implementations over the sample dataset.

Adapted from the finance-copilot backend (github.com/arunkonapala/finance-copilot);
each function returns a plain dict for the MCP layer to serialize.
"""

from collections import defaultdict
from datetime import date, timedelta

from finance_data import ACCOUNTS, BILLS, BUDGETS, GOALS, PORTFOLIO, TRANSACTIONS, USER_PROFILE

# Reminders created during the session (in-memory demo state).
REMINDERS: list[dict] = []


def get_accounts() -> dict:
    return {
        "accounts": ACCOUNTS,
        "net_worth": round(sum(a["balance"] for a in ACCOUNTS), 2),
    }


def get_transactions(month: str | None = None, category: str | None = None, limit: int = 50) -> dict:
    txns = TRANSACTIONS
    if month:
        txns = [t for t in txns if t["date"].startswith(month)]
    if category:
        txns = [t for t in txns if t["category"].lower() == category.lower()]
    return {"count": len(txns[:limit]), "transactions": txns[:limit]}


def analyze_spending(months: int = 3) -> dict:
    months = max(1, min(int(months or 3), 6))
    by_month = defaultdict(lambda: defaultdict(float))
    merchants = defaultdict(float)
    for t in TRANSACTIONS:
        if t["amount"] >= 0:
            continue
        by_month[t["date"][:7]][t["category"]] += -t["amount"]
        merchants[t["merchant"]] += -t["amount"]
    recent = sorted(by_month.keys(), reverse=True)[:months]
    breakdown = {
        m: {cat: round(v, 2) for cat, v in sorted(by_month[m].items(), key=lambda kv: -kv[1])}
        for m in sorted(recent)
    }
    totals = {m: round(sum(by_month[m].values()), 2) for m in sorted(recent)}
    top_merchants = sorted(merchants.items(), key=lambda kv: -kv[1])[:8]
    return {
        "months_analyzed": sorted(recent),
        "total_spend_per_month": totals,
        "spend_by_category_per_month": breakdown,
        "top_merchants_all_time": [{"merchant": m, "total": round(v, 2)} for m, v in top_merchants],
        "monthly_take_home_income": USER_PROFILE["monthly_take_home_income"],
    }


def get_budgets() -> dict:
    month = date.today().strftime("%Y-%m")
    actual = defaultdict(float)
    for t in TRANSACTIONS:
        if t["date"].startswith(month) and t["amount"] < 0:
            actual[t["category"]] += -t["amount"]
    rows = []
    for cat, budget in BUDGETS.items():
        spent = round(actual.get(cat, 0.0), 2)
        rows.append({
            "category": cat,
            "budget": budget,
            "spent_this_month": spent,
            "remaining": round(budget - spent, 2),
            "status": "over" if spent > budget else "on_track",
        })
    return {"month": month, "budgets": rows}


def get_bills(days_ahead: int = 14) -> dict:
    days_ahead = int(days_ahead or 14)
    today = date.today()
    bills = []
    for b in BILLS:
        due = today.replace(day=min(b["due_day"], 28))
        if due < today:
            next_month = (today.replace(day=1) + timedelta(days=32)).replace(day=1)
            due = next_month.replace(day=min(b["due_day"], 28))
        days_until = (due - today).days
        bills.append({**b, "next_due_date": str(due), "days_until_due": days_until,
                      "due_soon": days_until <= days_ahead})
    bills.sort(key=lambda b: b["days_until_due"])
    return {"today": str(today), "bills": bills,
            "total_monthly_bills": round(sum(b["amount"] for b in BILLS), 2),
            "active_reminders": REMINDERS}


def set_bill_reminder(bill_name: str, days_before: int = 3) -> dict:
    match = next((b for b in BILLS if b["name"].lower() == bill_name.lower()), None)
    if not match:
        return {"ok": False,
                "error": f"No bill named '{bill_name}'. Available: {[b['name'] for b in BILLS]}"}
    reminder = {"bill_name": match["name"], "days_before": int(days_before or 3),
                "amount": match["amount"], "due_day": match["due_day"]}
    REMINDERS.append(reminder)
    return {"ok": True, "reminder": reminder}


def get_portfolio() -> dict:
    holdings = []
    for h in PORTFOLIO["holdings"]:
        gain = round(h["market_value"] - h["cost_basis"], 2)
        holdings.append({**h, "gain_loss": gain,
                         "gain_loss_pct": round(gain / h["cost_basis"] * 100, 2)})
    alloc = defaultdict(float)
    for h in holdings:
        alloc[h["asset_class"]] += h["market_value"]
    total = PORTFOLIO["total_value"]
    return {
        "as_of": PORTFOLIO["as_of"],
        "total_value": total,
        "total_cost_basis": PORTFOLIO["total_cost_basis"],
        "total_gain_loss": round(total - PORTFOLIO["total_cost_basis"], 2),
        "holdings": holdings,
        "allocation_pct": {k: round(v / total * 100, 1) for k, v in alloc.items()},
        "risk_tolerance": USER_PROFILE["risk_tolerance"],
    }


def get_financial_goals() -> dict:
    goals = [{**g, "progress_pct": round(g["saved"] / g["target"] * 100, 1)} for g in GOALS]
    return {"profile": USER_PROFILE, "goals": goals}
