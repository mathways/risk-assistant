# Transaction Monitoring Policy

This demo policy defines how the risk engine should treat suspicious payment patterns.

## Escalation indicators

A transaction may require manual review when one or more of the following indicators are present:

- The amount is significantly higher than the customer's historical average.
- Several declined transactions happened within the last 24 hours.
- Transaction frequency increased sharply within a short time window.
- A payment is initiated from a low-trust device.
- The transaction is international and does not match previous customer behavior.

## Recommended actions

Low-risk transactions can be approved automatically if no external restriction applies.
Medium-risk transactions should use step-up authentication or additional verification.
High-risk transactions should be escalated for manual review before final approval.

## Engineering notes

Risk decisions must be explainable. The API response should include triggered rules, a risk score, a risk level, and a recommendation.
