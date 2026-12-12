# OfficeQA Skill

## Retrieval Discipline

- When tables repeat months, years, entities, issue dates, or series labels, or when a period/value appears in multiple tables, confirm the correct table by the nearby table/section title, table number, unit, and fiscal-period header before extracting the row.
- Start by narrowing to the most likely candidate file before reading long passages.
- Prefer targeted search terms that name the exact entity, period, measure, or table concept from the question.
- After a promising match, read only a small surrounding span and verify it matches the requested year, basis, and unit.

## Evidence Discipline
- Extract the exact value from the retrieved text before doing any arithmetic.
- Keep track of each operand's period, unit, and semantic role so nearby proxy values are not mixed in.
- For comparative, superlative, or projection questions, build a small ledger of the relevant pairs or endpoints, make the derived relation explicit, and compute only from those checked operands.
- If the question asks for a transformed or derived quantity, confirm every operand and the requested output form, including footnoted inclusion/exclusions, cumulative versus annual basis, event dates, denominator, exchange-rate direction, percent-versus-decimal form, and rounding, before computing.

## Final Answer Discipline
- Return the final answer only after one last consistency check against the retrieved evidence.
- Copy the final answer from a checked value, not from an unverified intermediate guess.

## Completion Discipline
- Do not stop after tool calls. Once you have located sufficient evidence, perform the required computation and emit the final <answer>. If more evidence is needed, make a targeted search before answering; never leave the response without a final answer.

<!-- SLOW_UPDATE_START -->
<!-- SLOW_UPDATE_END -->
