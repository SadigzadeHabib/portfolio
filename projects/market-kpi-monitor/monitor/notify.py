"""Send the alert digest to a chat webhook (Slack, Teams or Discord style JSON)."""
from __future__ import annotations

import json
import os
import urllib.request


def send(text: str, webhook: str | None = None) -> bool:
    """Post `text` if a webhook is configured; return True when something was sent."""
    webhook = webhook or os.environ.get("ALERT_WEBHOOK_URL")
    if not webhook:
        return False
    body = json.dumps({"text": text, "content": text}).encode()
    req = urllib.request.Request(webhook, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return 200 <= resp.status < 300


def digest(as_of, alerts) -> str:
    if alerts.empty:
        return f"Market KPI monitor, {as_of}: no alerts."
    icon = {"high": "🔴", "medium": "🟠", "info": "🔵"}
    lines = [f"Market KPI monitor, {as_of}: {len(alerts)} alert(s)"]
    lines += [f"{icon.get(a.severity, '•')} {a.date}  {a.message}" for a in alerts.itertuples()]
    return "\n".join(lines)
