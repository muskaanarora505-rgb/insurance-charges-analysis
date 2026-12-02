# Insurance Charges Analysis & Prediction

Find what drives medical insurance charges, test those drivers statistically, predict charges for new
customers with a prediction range, and turn the results into pricing and wellness recommendations.

**Stack:** Python, Pandas, SciPy, Statsmodels, Scikit-learn, Streamlit, Power BI.

**Live demo:** https://muskaan-insurance-estimator.streamlit.app/

## Key results

| | |
|---|---|
| Strongest driver | Smokers pay **3.8×** more (32.0K vs 8.4K), Welch t-test p < 1e-100, Cohen's d = 3.2 |
| Costliest segment | Obese smokers are **10.8% of customers but 34% of total charges** |
| Interaction effect | Obese smoker: **+33.2K/yr**; non-obese smoker: +13.4K/yr (OLS, HC3 robust errors) |
| OLS | Adjusted R² 0.749 → **0.865** after adding the smoker × obese interaction and age² |
| Final model | Linear Regression + engineered interactions: **CV R² 0.85, test R² 0.92, test MAE ≈ 2.0K** |
| Beat | Tuned Gradient Boosting (CV MAE 2.70K vs 2.56K), Random Forest, Decision Tree |
| Prediction range | 80% interval from out-of-fold residuals per risk segment (89.6% test coverage) |
| Business what-if | A smoker who quits saves ≈ 23.8K/yr; a 10% quit rate cuts portfolio cost by ≈ 3.6% |
| A/B test design | ≈ 1,300 customers per arm to detect a 10% drop in charges (80% power, α = 0.05) |

## What's inside

```
insurance_analysis.ipynb   full analysis (runs top to bottom)
features.py                shared feature engineering + risk segments
app.py                     Streamlit premium estimator (prediction + range + what-if levers)
models/                    saved pipeline + interval table (joblib)
powerbi/                   CSVs for the dashboard (scored data, estimator grid, tests, models)
figures/                   charts for slides / README
POWERBI_GUIDE.md           step-by-step dashboard build with DAX measures
```

### Notebook flow
1. Data quality (1 duplicate removed), EDA, smoker × BMI interaction
2. **Hypothesis tests:** Welch t-test, Mann-Whitney U, one-way ANOVA, Kruskal-Wallis, Levene, Tukey HSD,
   chi-square, effect size (Cohen's d)
3. **OLS:** VIF, Breusch-Pagan (heteroscedastic → HC3 robust SEs), interaction model, residual plots
4. **Box-Cox done correctly:** lambda fitted on train only and inverted with `inv_boxcox`. Shows that R² 0.84
   on the Box-Cox scale is only 0.64 in money, so the real fix was the missing interaction.
5. **5 models + 5-fold CV + GridSearchCV**, final model chosen on CV MAE (not on the test set)
6. Permutation importance, partial dependence, error analysis by segment
7. Prediction intervals, smoking-cessation scenario, A/B sample-size calculation
8. Export model + Power BI files

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook insurance_analysis.ipynb   # or run all cells in Colab (upload features.py too)
streamlit run app.py
```

**Deploy the app:** push this folder to GitHub → [share.streamlit.io](https://share.streamlit.io) →
New app → choose repo, `app.py` → Deploy. Keep `models/insurance_model.joblib` and `features.py` in the
repo, and keep `scikit-learn` pinned to the version that trained the model.

## Further work
- Add claims history, chronic conditions and lifestyle data; most remaining error is in non-smokers
  with unexplained high charges
- SHAP values for per-customer explanations; fairness check across sex and region
- Model monitoring (input drift, MAE by segment) and scheduled retraining
- Serve the model through FastAPI and feed Power BI from a scheduled scoring job instead of static CSVs
