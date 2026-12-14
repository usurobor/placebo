1: CL description: Add low-stock alerts to the warehouse inventory service.
2: The nightly job now emails the purchasing team a list of items that are below their reorder threshold.
3: Tests cover the alert calculation and the message text; tests for the email sending and the nightly entry point will follow in a later CL.
4: File: warehouse/alerts.py
5: import re
6: import smtplib
7: from dataclasses import dataclass
8: from email.message import EmailMessage
9: from typing import Iterable
10: SKU_PATTERN = re.compile(r"^[A-Z]{3}-\d{4}$")  # three capital letters, a hyphen, then four digits
11: LIMIT = 10
12: @dataclass(frozen=True)
13: class StockLevel:
14:     """The quantity of one item on hand, and the quantity below which it must be reordered."""
15:     sku: str
16:     on_hand: int
17:     reorder_threshold: int
18: @dataclass(frozen=True)
19: class LowStockAlert:
20:     """An item that needs reordering, with the number of units it is short by."""
21:     sku: str
22:     shortfall: int
23: def find_low_stock(levels: Iterable[StockLevel]) -> list[LowStockAlert]:
24:     """Return an alert for each item below its reorder threshold, largest shortfall first; items with a malformed SKU are ignored."""
25:     alerts = [
26:         LowStockAlert(level.sku, level.reorder_threshold - level.on_hand)
27:         for level in levels
28:         if level.on_hand < level.reorder_threshold and SKU_PATTERN.match(level.sku)
29:     ]
30:     return sorted(alerts, key=lambda alert: alert.shortfall, reverse=True)
31: def build_alert_message(alerts: list[LowStockAlert], recipients: list[str]) -> EmailMessage:
32:     """Build the plain-text email that lists each alert on its own line, addressed to the recipients."""
33:     message = EmailMessage()
34:     message["Subject"] = f"{len(alerts)} items are below their reorder threshold"
35:     message["To"] = ", ".join(recipients)
36:     message.set_content("\n".join(f"{alert.sku}: short by {alert.shortfall}" for alert in alerts))
37:     return message
38: def send_message(message: EmailMessage, smtp_host: str) -> None:
39:     """Send the message through the SMTP server at smtp_host, raising an exception if the server refuses it."""
40:     # Purchasing's relay only accepts unauthenticated connections from inside the warehouse network.
41:     with smtplib.SMTP(smtp_host, timeout=LIMIT) as connection:
42:         connection.send_message(message)
43: # TODO: email the purchasing team when an item drops below its reorder threshold.
44: # Called by the nightly scheduler entry in deploy/cron.yaml.
45: def send_low_stock_email(levels: list[StockLevel], recipients: list[str], smtp_host: str, snoozed_skus: set[str]) -> None:
46:     """Email purchasing one message listing the low-stock items, leaving out snoozed items unless they are far below their threshold and not temporary (TMP-), or send nothing if there are none."""
47:     thresholds = {level.sku: level.reorder_threshold for level in levels}
48:     alerts = [alert for alert in find_low_stock(levels) if alert.sku not in snoozed_skus or alert.shortfall > thresholds[alert.sku] // 2 and not alert.sku.startswith("TMP-")]
49:     if not alerts:
50:         return
51:     send_message(build_alert_message(alerts, recipients), smtp_host)
52: File: warehouse/alerts_test.py
53: import unittest
54: from warehouse.alerts import LowStockAlert, StockLevel, build_alert_message, find_low_stock
55: class AlertsTest(unittest.TestCase):
56:     def test_alerts_list_the_largest_shortfall_first(self):
57:         levels = [StockLevel("ABC-0001", 4, 5), StockLevel("ABC-0002", 1, 5)]
58:         self.assertEqual([alert.sku for alert in find_low_stock(levels)], ["ABC-0002", "ABC-0001"])
59:     def test_message_lists_one_line_per_alert(self):
60:         self.assertIn("ABC-0001: short by 3", build_alert_message([LowStockAlert("ABC-0001", 3)], ["a@x.com"]).get_content())