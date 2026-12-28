# Step 3: Decompose the metric (driver tree)

Write the tree before touching segments. The goal is one sentence: "the metric moved because component X moved, not Y."

## Patterns

- **Ratio:** `metric = numerator / denominator`. Which one moved, or did both move at different speeds?
- **Product:** `revenue = traffic x conversion x AOV`. `ROAS = revenue / spend`.
- **Sum of parts:** total = sum of segments. Contribution of each (see [analysis methods](analysis-methods.md)).
- **Funnel:** entries at step N-1 vs completions at step N.
- **Distribution:** median vs IQR vs tails vs mean/median gap.

## Method

1. Draw the tree down to inputs you can actually measure.
2. Compute each component's change over the anomaly window vs baseline.
3. For multiplicative metrics, use log-change so contributions add up: `ln(new/old)` per factor.
4. Mark the component that explains most of the delta. Continue the investigation only on that component.
5. Record components you could not measure.

## Traps

- Investigating the ratio when only the denominator moved.
- A numerator drop that is really a denominator inflation (for example a traffic surge of low-intent users).
- Components that move in opposite directions and hide each other.
