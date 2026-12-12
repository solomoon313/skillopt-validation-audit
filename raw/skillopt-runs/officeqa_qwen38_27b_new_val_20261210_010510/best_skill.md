# OfficeQA Skill

## Retrieval Discipline

- Unit conflict rule: the explicit table unit line controls. Do not infer a different scale from magnitude, neighboring tables, or cross-currency plausibility; record table unit, requested unit, conversion factor, and converted value.
- Start by narrowing to the most likely candidate file before reading long passages.
- Prefer targeted search terms that name the exact entity, period, measure, or table concept from the question.
- After a promising match, read only a small surrounding span and verify it matches the requested year, basis, and unit.

- When an oracle parsed page or supplied page identifies the source, use it to choose the file/table, then verify the exact row, column, and cell in the local file before calculating.
- If a bare value, month, or generic period search is noisy or returns coincidental matches, pivot to exact table titles, row labels, abbreviations, or distinctive footnote phrases, then read a small anchored span.
- If an exact numeric search fails because of commas, decimals, or OCR spacing, search for the row label, table heading, or date and read a small span instead of treating the value as absent.
- Confirm the table title and column role match the requested scope before extracting: calendar versus fiscal, opening/closing balance versus period change, total versus component, and the exact month/date column.
- Convert relative or vague date phrases to the exact reporting row; if a date matches multiple tables, choose the row by table title, section, column header, and unit.

## Evidence Discipline
- Extract the exact value from the retrieved text before doing any arithmetic.
- Keep track of each operand's period, unit, and semantic role so nearby proxy values are not mixed in; maintain a compact ledger of file/page, table, row, column, raw value, unit, sign, date, and relevant footnote. Confirm the chosen row/column by header hierarchy, subtotal identity, or footnote scope before arithmetic; for changes, rates, shares, or projections, compute only from checked level values or matching total rows and cross-foot printed totals when scope is ambiguous. Normalize all operands to the same scale and currency using the conversion factors stated in the table header.
- If the question asks for a transformed or derived quantity, compute only after confirming every operand.

## Final Answer Discipline
- Return the final answer only after one last consistency check against the retrieved evidence.
- Copy the final answer from a checked value, not from an unverified intermediate guess.

- Apply the requested rounding, decimal/percentage form, comma usage, brackets, sign convention, and character restrictions only after the checked numeric result is established; copy the formatted answer from the verified calculation.

## Completion, Calculation, and Formatting Discipline
- Never end a turn without a terminal action: either make one targeted tool call or emit <answer>...</answer>. If oracle parsed pages contain all needed rows, immediately extract the ordered value set, state the formula, and compute; do not make empty or generic tool calls. For OLS, smoothing, trimmed means, z-scores, or volatility, write the extracted ordered list, N, and formula before arithmetic; local tools are only for one missing operand or a direct unit/table-title conflict.
- For compound or multi-step questions, make a short checklist: exact table/source, period, entity, unit, intermediate value, and final transformation. Resolve intermediates in order before computing the final answer; do not stop at partial sums or intermediate estimates.
- If a required period or value is missing from the first file, retry with the table identifier, entity name, unit phrase, and adjacent bulletin before stopping. For chart or exhibit questions, ground counts or features in plotted data when available; do not infer visual features solely from surrounding prose.
- Preserve the unit, symbol, and rounding required by the question in the final answer, including % for percentages, currency or unit labels when requested, and the requested precision without extra explanation.
- Numerical and table conventions:
  - Unless the question explicitly asks for sample standard deviation, treat the extracted set as the full population and use population variance/standard deviation, dividing by N.
  - Coefficient of variation is the relevant standard deviation divided by the mean.
  - Use natural logarithm for ln; log growth rate is ln(x_t / x_{t-1}); geometric mean of positive values is exp(mean(ln(x))); a 1:2:1 triangular moving average is (x_{t-1} + 2*x_t + x_{t+1}) / 4.
  - Strip footnote markers, superscripts, asterisks, revised/estimated tags, and stray column artifacts from numbers before calculation; e.g., 2/155,598 should be read as 155,598 after verifying column alignment.
  - Map numbers to headers by column position and carry forward missing years; ignore cumulative, comparable, annual, or to-date rows unless the question explicitly asks for them.
  - Convert the table's stated unit to the requested unit before arithmetic, and keep the conversion explicit, e.g., thousands to millions by dividing by 1,000.
  - For multi-year calculations, extract one labeled value per requested period; if multiple pages/files overlap, use the actual/final row for each year unless the question explicitly asks for estimates.

<!-- SLOW_UPDATE_START -->
<!-- SLOW_UPDATE_END -->
