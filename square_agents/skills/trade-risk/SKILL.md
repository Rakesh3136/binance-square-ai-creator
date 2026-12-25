# Trade Risk Skill

## Goal
Independently review a proposed Spot order plan before it reaches the owner.

## Checks
- Confirm demo/testnet or explicitly enabled production environment.
- Validate symbol filters, quantity precision, price precision and minimum notional.
- Calculate maximum loss from entry to invalidation and proposed quantity.
- Enforce configured per-trade, daily-loss, exposure and open-order limits.
- Reject stale prices, duplicate client order IDs and missing stop/invalidation.
- Explain fees, slippage and gap risk where estimable.

## Authority
This skill may produce a risk report and order preview only. A separate executor
must obtain exact-payload owner approval through ControlGate immediately before
placing or cancelling an order.

## Prohibitions
No withdrawals, transfers, margin, futures or key management.
