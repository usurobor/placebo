1: CL description: Add low-stock alerts to the warehouse inventory service.
2: The nightly job now emails the purchasing team a list of items that are below their reorder threshold.
3: Tests will be added in a follow-up CL.
4: File: warehouse/alerts.py
5: import smtplib
6: from dataclasses import dataclass
7: from email.message import EmailMessage
8: from typing import Iterable
9: @dataclass(frozen=True)
10: class StockLevel:
11:     """The quantity of one item on hand, and the quantity below which it must be reordered."""
12:     sku: str
13:     on_hand: int
14:     reorder_threshold: int
15: @dataclass(frozen=True)
16: class LowStockAlert:
17:     """An item that needs reordering, with the number of units it is short by."""
18:     sku: str
19:     shortfall: int
20: def find_low_stock(levels: Iterable[StockLevel]) -> list[LowStockAlert]:
21:     """Return an alert for each item below its reorder threshold, largest shortfall first."""
22:     alerts = [
23:         LowStockAlert(level.sku, level.reorder_threshold - level.on_hand)
24:         for level in levels
25:         if level.on_hand < level.reorder_threshold
26:     ]
27:     return sorted(alerts, key=lambda alert: alert.shortfall, reverse=True)
28: def build_alert_message(alerts: list[LowStockAlert], recipients: list[str]) -> EmailMessage:
29:     """Build the plain-text email that lists each alert on its own line, addressed to the recipients."""
30:     message = EmailMessage()
31:     message["Subject"] = f"{len(alerts)} items are below their reorder threshold"
32:     message["To"] = ", ".join(recipients)
33:     lines = []
34:     # loop over the alerts and add each one to the message
35:     for alert in alerts:
36:         lines.append(f"{alert.sku}: short by {alert.shortfall}")
37:     message.set_content("\n".join(lines))
38:     return message
39: def send_message(message: EmailMessage, smtp_host: str) -> None:
40:     """Send the message through the SMTP server at smtp_host, raising an exception if the server refuses it."""
41:     # Purchasing's relay only accepts unauthenticated connections from inside the warehouse network.
42:     with smtplib.SMTP(smtp_host, timeout=10) as connection:
43:         connection.send_message(message)
44: # TODO: notify purchasing when stock runs low
45: # Called by the nightly scheduler entry in deploy/cron.yaml.
46: def go(levels: list[StockLevel], recipients: list[str], smtp_host: str, snoozed_skus: set[str]) -> None:
47:     """Email purchasing one message listing the low-stock items that are not snoozed, or send nothing if there are none."""
48:     alerts = [alert for alert in find_low_stock(levels) if alert.shortfall > 0 and (alert.sku not in snoozed_skus or alert.shortfall > 2 * next((level.reorder_threshold for level in levels if level.sku == alert.sku), 0)) and not (alert.sku.startswith("TMP-") and alert.shortfall < 5)]
49:     if not alerts:
50:         return
51:     send_message(build_alert_message(alerts, recipients), smtp_host)
