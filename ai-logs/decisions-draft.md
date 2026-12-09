# DECISIONS.md draft notes

Raw notes collected during sessions. Condensed into the 1-page `DECISIONS.md` at the end.

## Models chosen and why

## Rate-limit handling

## Tried and dropped

## Where the agent still fails
- (01-kit-understanding) Dev booking ceiling is 59/60: slot S0118E has 1 place left but labels D052 and D055 both expect it booked; in a sequential run the second gets 409 → awaiting_customer.
- (01-kit-understanding) Labels D002/D060 expect `vehicle: null` for customers with a single named car, unlike D007/D016/D043; both are acceptable_abstain.
