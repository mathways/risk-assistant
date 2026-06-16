# KYC and Customer Verification Policy

This demo policy describes simplified customer verification rules for a software engineering portfolio project.

## New customers

New customer accounts may require additional controls during the first two weeks after registration.
This does not mean that activity is fraudulent. It only means that the system should monitor activity more carefully.

## Device trust

Device trust is a technical signal based on login history, device fingerprint stability, and unusual access behavior.
A low device trust score should increase transaction risk and may trigger additional verification.

## Auditability

Every automated decision should be logged with input features, risk level, triggered rules, and model version.
Engineers should avoid black-box decisions when building systems for regulated domains.
