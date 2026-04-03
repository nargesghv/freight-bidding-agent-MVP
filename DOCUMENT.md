# Architecture Document

## Goal

Build a freight bidding agent MVP that cuts quote turnaround from hours to seconds by automating intake, rate collection, validation, price selection, and markup application.

---

## Agent loop

This solution uses a **bounded LangGraph workflow** instead of an open-ended chatbot.

### Flow
1. **Validate request**
   - check required fields
   - reject malformed or impossible inputs early

2. **Normalize request**
   - assign a request ID
   - derive lane metadata
   - classify domestic vs. international shipment

3. **Collect rates**
   - call mock carrier adapters
   - validate serviceability
   - enforce a carrier timeout rule

4. **Benchmark and select**
   - exclude unsupported, overweight, late, or timed-out quotes
   - choose the cheapest valid rate

5. **Apply markup**
   - 10% default
   - 5% for preferred customers

6. **Finalize response**
   - return structured JSON with the selected quote, rejected quotes, and workflow status

---

## State management

The graph shares a single state object across all nodes.

### Shared state
- `input`
- `normalized_request`
- `carrier_quotes`
- `invalid_quotes`
- `selected_quote`
- `final_quote`
- `status`
- `errors`
- `audit_trail`

This keeps the workflow easy to debug and easy to productionize later. For the MVP, the state lives in memory. In production, I would swap in a durable store such as **Redis** or **Postgres**.

---

## Why LangGraph

LangGraph is a good fit because this is a stateful operational workflow with multiple steps, branching, and shared context. The graph keeps orchestration separate from business logic, which makes the code easier to test and extend.

---

## Failure modes and handling

### 1. Invalid request input
**Example:** missing destination, negative weight, unsupported cargo type  
**Handling:** fail fast during validation and return an error with details.

### 2. Carrier timeout
**Example:** one provider is too slow or unavailable  
**Handling:** mark that quote as invalid with a timeout reason and continue with remaining carriers.

### 3. No valid quotes
**Example:** all carriers reject the shipment or miss the timeline  
**Handling:** return a failed quote result with structured rejection reasons.

### 4. Business rule drift
**Example:** markup policies change by customer tier, lane, or season  
**Handling:** move pricing rules into versioned config or a policy service.

### 5. Duplicate requests
**Example:** the same freight request is submitted more than once  
**Handling in production:** add idempotency keys and request fingerprinting.

### 6. Partial provider outages
**Example:** some carrier integrations work while others fail  
**Handling:** return the best available quote and keep provider-level errors in the response and logs.

---

## What I would swap in for production

### Replace mocks with real integrations
- carrier APIs
- lane and serviceability checks
- contract pricing and surcharge tables

### Durable execution
- Redis or Postgres for checkpoints
- retry policies for transient failures
- queue-backed processing for slower providers

### Observability
- structured logs
- tracing for graph execution
- latency and provider failure metrics
- audit logs for quote decisions

### Human-in-the-loop
- manual approval for expensive quotes
- fallback review when no valid quotes are found
- override flow for special customers or lanes

### Smarter ranking
The current MVP picks the cheapest valid quote. A production version should also consider:
- carrier reliability
- historical lane performance
- margin floors
- customer preferences
- promised delivery date

---

## Next things I would build

1. free-text or email request parsing into structured shipment fields
2. persistent quote history
3. configurable pricing policy engine
4. real provider integrations
5. human approval and override steps
6. ranking based on quote acceptance, reliability, and SLA outcomes

---

## Summary

This MVP is intentionally focused. It shows a practical way to model the AMZ Prep freight quoting workflow as a Python + LangGraph application that is easy to understand now and easy to extend later.
