# Revenue / ratio playbook

For revenue, DRR (daily recurring revenue), cost, ROAS and any metric that is a ratio or a product of other metrics. Run [preflight](../references/preflight.md) first.

1. **Write the driver tree** ([decomposition](../references/decomposition.md)). Examples: `revenue = traffic × conversion × AOV`; `ROAS = revenue ÷ spend`; `cost = volume × unit price`.
2. **Measure each factor's change** in log terms so contributions add up. Find the factor that explains most of the move.
3. **Price / volume / mix** where the metric has line items: price at constant volume, volume at constant mix, and mix.
4. **Both sides of a ratio.** A ROAS drop can be revenue down, spend up, or spend up faster than revenue.
5. **Timing mismatches:** revenue attributed after spend, delayed conversions, settlement lag. Use the lag-aware incomplete-bucket check in preflight.
6. **Localise on the factor that moved** with the shared methods. Check offsetting factors (price up, volume down).

Traps: investigating the ratio when one component is a pure denominator effect; mixing currencies, time zones or attribution windows between numerator and denominator; mid-window changes to billing, attribution or settlement rules.

## Contract
- **Inputs:** component series, grain, definition of the ratio.
- **Needs:** each factor on the same window and time basis; line-item data for step 3.
- **Outputs:** the factor that moved with its share, price/volume/mix split, limitations.
- **Stop:** a timing or definition mismatch between numerator and denominator is found (report as primary finding).
- **Sources:** Optional PostHog adapter: `execute-sql` or insights per component; manual component series or SQL results.
