from pydantic import Field

from .runtime import BaseRecord, Number


class Record(BaseRecord):
    period: str = Field(pattern=r"^[0-9]{4}-Q[1-4]$")
    revenue: Number
    profit: float = Field(ge=-1e16, le=1e16)
    debt: Number
    equity: float = Field(ge=-1e16, le=1e16)


def analyze(rows):
    """Use the latest disclosure per quarter. Amounts are INR crore."""
    series = {}
    for r in rows:
        series.setdefault(r.entity, {}).setdefault(r.period, r)
    result = {}
    for company, reports in series.items():
        period = max(reports)
        r = reports[period]
        year, q = int(period[:4]), int(period[-1])
        prev = reports.get(
            f"{year if q > 1 else year - 1:04d}-Q{q - 1 if q > 1 else 4}"
        )
        result[company] = dict(
            period=period,
            net_margin=round(100 * r.profit / r.revenue, 2) if r.revenue else None,
            debt_equity=round(r.debt / r.equity, 3) if r.equity > 0 else None,
            revenue_qoq=round(100 * (r.revenue / prev.revenue - 1), 2)
            if prev and prev.revenue
            else None,
        )
    return result
