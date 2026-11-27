def format_currency(value):

    if value >= 10000000:
        return f"₹{value/10000000:.2f} Cr"

    if value >= 100000:
        return f"₹{value/100000:.2f} L"

    if value >= 1000:
        return f"₹{value/1000:.1f} K"

    return f"₹{value:,.0f}"

def risk_indicator(x):

    if x >= 80:
        return f"🔴 {x:.0f}%"

    if x >= 60:
        return f"🟠 {x:.0f}%"

    if x >= 30:
        return f"🟡 {x:.0f}%"

    return f"🟢 {x:.0f}%"