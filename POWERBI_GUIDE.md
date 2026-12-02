# Power BI Dashboard — Build Guide

All data comes from `powerbi/`, which `insurance_analysis.ipynb` produces. The dashboard shows
the **model output** (predictions, residuals, importance, what-if), not only raw charts.

> **Mac users:** Power BI Desktop runs only on Windows. Options: a college lab PC, a Windows VM
> (Parallels/UTM), or build directly in the browser at app.powerbi.com (Create → Upload file,
> then edit the semantic model on the web).

---

## 1. Load the data (Home → Get data → Text/CSV)

| Table | File | Rows | Used for |
|---|---|---|---|
| `insurance_scored` | insurance_scored.csv | 1,337 | Main fact table: actual and predicted charges, residual, segment, saving_if_quit |
| `premium_estimator` | premium_estimator.csv | 171,456 | What-if estimator (every input combination → prediction + 80% range) |
| `model_comparison` | model_comparison.csv | 5 | Model performance page |
| `feature_importance` | feature_importance.csv | 6 | Driver ranking |
| `hypothesis_tests` | hypothesis_tests.csv | 7 | Statistics page |

In Power Query, check the types: `charges`, `predicted_charges`, `residual`, `saving_if_quit` are
Decimal; `age`, `children` are Whole number; everything else is Text.
**No relationships are needed** — each table feeds its own visuals.

Sort columns (Column tools → Sort by column):
- `bmi_category`: add a column `bmi_order = SWITCH([bmi_category],"Under",1,"Normal",2,"Over",3,"Obese",4)` and sort by it.

## 2. Measures (Modeling → New measure)

Create a blank table `_Measures` (Enter data → empty) to hold these.

```DAX
Policies = COUNTROWS(insurance_scored)

Avg Charge = AVERAGE(insurance_scored[charges])

Total Charges = SUM(insurance_scored[charges])

Smoker % = DIVIDE(CALCULATE([Policies], insurance_scored[smoker] = "yes"), [Policies])

Smoker Cost Ratio =
DIVIDE(
    CALCULATE([Avg Charge], insurance_scored[smoker] = "yes"),
    CALCULATE([Avg Charge], insurance_scored[smoker] = "no")
)

High-Risk Share =
DIVIDE(CALCULATE([Policies], insurance_scored[risk_segment] = "High: smoker & obese"), [Policies])

High-Risk Cost Share =
DIVIDE(CALCULATE([Total Charges], insurance_scored[risk_segment] = "High: smoker & obese"), [Total Charges])

-- model quality, computed on the held-out test rows only
Test MAE =
CALCULATE(AVERAGEX(insurance_scored, ABS(insurance_scored[residual])), insurance_scored[dataset] = "Test")

Test R2 =
VAR t = FILTER(insurance_scored, insurance_scored[dataset] = "Test")
VAR m = AVERAGEX(t, insurance_scored[charges])
VAR ssr = SUMX(t, (insurance_scored[charges] - insurance_scored[predicted_charges]) ^ 2)
VAR sst = SUMX(t, (insurance_scored[charges] - m) ^ 2)
RETURN 1 - DIVIDE(ssr, sst)

-- premium estimator (one row is left once every slicer has a single value)
Estimated Charge =
IF(HASONEVALUE(premium_estimator[age]) && HASONEVALUE(premium_estimator[bmi])
   && HASONEVALUE(premium_estimator[children]) && HASONEVALUE(premium_estimator[smoker])
   && HASONEVALUE(premium_estimator[sex]) && HASONEVALUE(premium_estimator[region]),
   SELECTEDVALUE(premium_estimator[predicted_charge]))

Estimate Range =
IF(NOT ISBLANK([Estimated Charge]),
   FORMAT(SELECTEDVALUE(premium_estimator[low_80]), "#,0") & " – " &
   FORMAT(SELECTEDVALUE(premium_estimator[high_80]), "#,0"),
   "Pick one value in every slicer")
```

### What-if parameter: smoking-cessation programme
Modeling → New parameter → Numeric range: name `Quit Rate`, 0 to 50, increment 5, default 10.
This creates the table `'Quit Rate'` and a slicer. Then:

```DAX
Expected Saving = 'Quit Rate'[Quit Rate Value] / 100 * SUM(insurance_scored[saving_if_quit])

Saving % of Portfolio = DIVIDE([Expected Saving], SUM(insurance_scored[predicted_charges]))
```

## 3. Pages

**Page 1 — Executive Overview**
- Cards: `Policies`, `Avg Charge`, `Smoker %`, `Smoker Cost Ratio`, `High-Risk Cost Share`
- Clustered bar: Avg Charge by `risk_segment`
- Donut: Total Charges by `risk_segment` (shows how few high-risk customers drive a large share of cost)
- Slicers: region, sex, age_group
- Text box headline: *"Smokers cost 3.8× more; obese smokers are the costliest segment."*

**Page 2 — Cost Drivers**
- **Matrix**: rows `smoker`, columns `bmi_category`, values `Avg Charge`, with background colour
  conditional formatting. This is the key visual: it shows the smoker × obesity interaction.
- Scatter: x `age`, y `charges`, legend `smoker` (three cost bands are visible)
- Line: Avg Charge by `age`, legend `smoker`
- Bar: `feature_importance[feature]` by `share_pct`
- Table: `hypothesis_tests` (test, p_value, significant_at_5pct)

**Page 3 — Model Performance**
- Cards: `Test R2`, `Test MAE`
- Scatter: x `charges`, y `predicted_charges`, filter `dataset = Test`, legend `risk_segment`
  (Analytics pane → add a y = x reference line if your version supports it, or a constant line)
- Column: Avg of `residual` by `risk_segment` (where the model under- or over-predicts)
- Table: `model_comparison` (Model, CV R2, CV MAE, Test R2, Test MAE)
- Text: *"Linear Regression with a smoker × obese interaction beat tuned Gradient Boosting on CV MAE."*

**Page 4 — Premium Estimator (what-if)**
- Slicers on `premium_estimator`: age (Single value slider), bmi (Single value), children,
  smoker, sex, region (all dropdowns, **Single select ON**)
- Cards: `Estimated Charge`, `Estimate Range`, and `risk_segment` (Card on first value)
- This runs the ML model's output inside Power BI with no Python runtime.

**Page 5 — Business Impact**
- `Quit Rate` slicer
- Cards: `Expected Saving`, `Saving % of Portfolio`
- Text: the A/B test design from the notebook (about 1,300 customers per arm to detect a 10% drop)
- Footnote: *Model-based what-if on observational data, not a causal estimate.*

## 4. Polish
- One colour per risk segment, used on every page (e.g. High = red, Elevated = orange,
  Moderate = amber, Standard = grey).
- Add navigation buttons (Insert → Buttons → Navigator → Page navigator).
- Add tooltips on the scatter showing age, bmi, smoker, actual, predicted.

## 5. Publish / share
1. Save `Insurance_Charges.pbix` in this folder.
2. Home → Publish → My workspace (sign in with the college Microsoft account).
3. Public link: in Power BI Service, File → Embed report → **Publish to web**, if your tenant allows it.
   If it doesn't, export to PDF (File → Export → PDF) and add page screenshots to the GitHub README.
4. Put the link (or the PDF) on the resume and in the README.

## 6. Interview talking points
- "The dashboard shows decisions, not just charts: the estimator page gives a price with a
  range, and the impact page shows the saving from a cessation programme."
- "Predictions are precomputed in Python and loaded as a table, so the dashboard needs no Python
  runtime or gateway and stays fast."
- "In production I would refresh the scored table on a schedule (Dataflow/Fabric pipeline), and
  use row-level security if agents should only see their own region."
