# Clinic no-show risk, SMS reminder targeting, and cautious overbooking

**Portfolio project** · Morgan Navaya, M.S. Analytics, Saint Louis University
Concept clinic: Morut Medical Clinic, Harare, Zimbabwe

A small outpatient clinic that overbooks blindly wastes clinician time when patients do show, and under-fills the day when they do not. This project predicts the probability that a scheduled appointment will be a no-show, turns those probabilities into **expected attendance**, and then answers two operational questions with the held-out test period:

1. **Who should get an extra SMS reminder**, and how many messages would that take each week?
2. **How much careful overbooking** could fill idle slots without creating overflow?

> The dataset used here is **entirely synthetic**. It is not from any real patient, clinician, or clinic. It is a stand-in designed around a Harare outpatient setting so the modelling pipeline can be built without protected health information.

---

## What this project shows

| Stage | Question | Result (held-out Oct–Dec 2025) |
|---|---|---|
| **1. Risk model** | Can we rank and calibrate no-show risk? | Logistic regression: ROC-AUC **0.670**, Brier **0.179** |
| **1. Utilization** | How full is the clinic really? | Booked utilization 78.2%, but observed attendance only **57.1%** of slots |
| **2. Error analysis** | Where does the model under- or over-predict? | Largest miss: bookings made **31+ days** ahead (50.7% no-show vs 0.444 predicted) |
| **2. Reminder policy** | Which rule, and how many SMS per week? | **Remind if p̂ ≥ 0.30 and no SMS yet**: ≈ **60 messages/week**, precision **43.5%**, recall **59.8%** |
| **3. Overbooking** | Can capped overbooking fill idle slots safely? | **Cap 1 extra per clinician-day**: idle slots down **278** (worst case) / **205.7** (expected), **0** overflow days |

---

## Problem

For each scheduled visit, estimate

\[
P(\text{no-show} \mid \text{booking features})
\]

and, for each day (or week),

\[
\text{expected attended} = \sum_i (1 - \hat{p}_i)
\]

compared with that day's slot capacity.

---

## Data

### Synthetic Harare clinic (this repo)

`src/generate_synthetic.py` builds a 2025 calendar for a four-clinician outpatient clinic in Harare.

| | |
|---|---|
| Appointments | 23,565 |
| Unique patients | 5,064 |
| Clinicians | 4 |
| Window | 2 Jan 2025 – 31 Dec 2025 |
| Overall no-show rate | **23.3%** |
| SMS reminder rate | 67.1% |

The clinic is modelled as open Monday–Friday 08:00–17:00 and Saturday 08:00–12:00, closed Sundays and [Zimbabwe public holidays](data/raw/zimbabwe_holidays_2025.json) (20-minute slots; all four clinicians on weekdays, two on Saturday). Columns include lead time, weekday and hour, service type (general consult, antenatal, chronic/HIV-NCD follow-up, child immunization, lab), age group, sex, a distance / transport band, prior visits and prior no-shows, an SMS reminder flag, cash vs medical aid, a rainy-season flag (set for November through March; Harare rains usually start around mid-November), a public-holiday flag, and a holiday-adjacent flag.

The public-holiday flag is **always 0 in the booked file**, because the clinic is closed on holidays and no appointments are generated on those dates. `holiday_adjacent` is the useful operational feature (the working day before or after a closure).

No-show labels are drawn from a logistic data-generating process that depends on lead time, prior no-shows, reminders, transport distance, rainy season, payment type, service mix, and a small patient-level frailty term. Assumptions are documented in the generator's module docstring.

Files:

- `data/raw/synthetic_appointments.csv` — the clinic-visible table
- `data/raw/daily_capacity.csv` — per-clinician slot capacity
- `data/raw/synthetic_dgp_truth.csv` — latent DGP probability and frailty, **for diagnostics only, not for modelling**

### Public comparison option

A natural next dataset is the public **[Medical Appointment No Shows](https://www.kaggle.com/datasets/joniarroba/noshowappointments)** corpus (Jaqueline Hoppen / Municipal Health Department of Vitória, Espírito Santo, Brazil). It has roughly 110,000 scheduled visits with a show / no-show label, lead time, SMS reminders, neighbourhood, age, and a handful of clinical flags.

It is useful as a *public, real-world* check on the same methods, but it is not a Harare clinic: booking culture, transport, rainy-season effects, and service mix all differ. This repo does not download it automatically (Kaggle terms / credentials). A follow-up could rerun the same pipeline on that file and compare calibration and lead-time effects, without treating the two populations as interchangeable.

---

## Approach

1. **Generate** appointment-level data, with history features computed from the same patient's visits with an *earlier appointment date* (see limitations).
2. **Time-based split** — split by appointment date: train on appointments before 1 Oct 2025 (17,858 rows, 22.2% no-show); test on Oct–Dec 2025 (5,707 rows, 26.4% no-show, 76 clinic days). The test window includes the start of the rains, so it is a mild distribution shift, closer to deployment than a random split.
3. **Models** — logistic regression (interpretable linear baseline) and `HistGradientBoostingClassifier`, both on the same feature set: lead time, hour, month, prior no-shows and visits, reminder, rainy season, public holiday, holiday-adjacent, weekday, service type, age group, sex, distance band, payment type, and clinician.
4. **Metrics** — ROC-AUC, PR-AUC (average precision), Brier score, and a calibration (reliability) diagram. The primary model is the one with the **lower Brier score**, because expected attendance depends on probability quality, not just ranking.
5. **Utilization** — for each test day and ISO week, compare booked volume and slot capacity with Σ(1 − p̂) and with observed attendance.
6. **Error analysis and reminder policy** (`src/reminder_policy.py`) — slice test-set performance by service, lead time, month / season, distance, prior no-shows, and SMS status; sweep threshold rules for targeted SMS.
7. **Overbooking simulation** (`src/overbooking_sim.py`) — add capped extra slots per clinician-day based on expected utilization and evaluate against **observed** attendance under worst-case and expected-show scenarios.
8. **Dashboard** — Streamlit app with three tabs: risk & utilization, reminder policy, overbooking simulation. It reads saved artifacts and does not retrain.

---

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/generate_synthetic.py   # synthetic data
python src/train_baseline.py       # models, scoring, utilization
python src/reminder_policy.py      # error analysis + SMS policy
python src/overbooking_sim.py      # overbooking simulation
pytest -q                          # 9 smoke / invariant tests
streamlit run src/app.py           # dashboard
```

`notebooks/01_eda_baseline.ipynb` walks through the data, baseline model, and utilization artifacts.

---

## Results 1 — Baseline model and utilization

All figures are from the held-out **October–December 2025** test set after a single seeded run.

| Model | ROC-AUC | PR-AUC | Brier | Mean p̂ |
|---|---:|---:|---:|---:|
| **Logistic regression (primary)** | **0.670** | **0.446** | **0.179** | 0.253 |
| Hist. gradient boosting | 0.651 | 0.409 | 0.184 | 0.235 |

Test-set prevalence is 0.264, so a chance classifier would have PR-AUC of 0.264. Logistic regression is both the better ranker and the better-calibrated model on this (mostly additive) synthetic process. Mean predicted risk (0.253) is slightly below the observed 26.4% no-show rate — consistent with a rainy-season uptick in the test window that is only partly captured by the `rainy_season` flag.

**Top features** (permutation importance, drop in ROC-AUC when shuffled): prior no-shows, lead time, SMS reminder, distance / transport band, service type, age group, rainy season, and payment type. `public_holiday` contributes nothing, as expected (it is constant). Sex and prior visit *count* (as opposed to prior no-shows) are weak.

**Utilization, test period (76 clinic days):**

| | |
|---|---|
| Slot capacity | 7,116 |
| Booked | 5,707 (mean booked utilization **78.2%**) |
| Expected attended Σ(1 − p̂) | **4,261** |
| Observed attended | **4,198** |
| Mean expected utilization | 57.6% |
| Mean observed utilization | 57.1% |

Expected and observed attendance are close in aggregate, which is what you want if the probabilities will feed an overbooking rule. That closeness should be read cautiously: the labels were generated from a process the model can recover. Real clinic data will be noisier.

![ROC and precision-recall curves](reports/roc_pr_curves.png)
![Calibration](reports/calibration.png)
![Feature importance](reports/feature_importance.png)
![Daily utilization](reports/utilization_daily.png)

---

## Results 2 — Error analysis and SMS reminder policy

Script: [`src/reminder_policy.py`](src/reminder_policy.py) · Tables: [`reports/error_analysis.csv`](reports/error_analysis.csv), [`reports/reminder_policy.csv`](reports/reminder_policy.csv)

### Where the model is off

Calibration error = mean predicted p̂ − observed no-show rate (negative = the model under-predicts no-shows). ROC-AUC is reported only for slices with at least 30 rows and both outcomes.

| Slice | n | No-show rate | Mean p̂ | Calibration error | Brier | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|
| **All test appointments** | 5,707 | 26.4% | 0.253 | −0.011 | 0.179 | 0.670 |
| Antenatal | 548 | 23.7% | 0.266 | +0.028 | 0.170 | 0.668 |
| Child immunization | 155 | 17.4% | 0.134 | −0.040 | 0.140 | 0.629 |
| Chronic / HIV-NCD | 1,243 | 22.7% | 0.218 | −0.009 | 0.166 | 0.649 |
| General consult | 3,250 | 28.4% | 0.268 | −0.016 | 0.185 | 0.676 |
| Lab | 511 | 28.8% | 0.272 | −0.016 | 0.192 | 0.649 |
| Same day (0) | 734 | 27.0% | 0.269 | −0.001 | 0.188 | 0.634 |
| Lead time 1–2 days | 1,438 | 20.2% | 0.202 | −0.000 | 0.156 | 0.613 |
| Lead time 3–7 days | 845 | 21.2% | 0.212 | +0.000 | 0.163 | 0.621 |
| Lead time 8–14 days | 1,229 | 26.0% | 0.247 | −0.014 | 0.178 | 0.667 |
| Lead time 15–30 days | 1,161 | 31.8% | 0.295 | −0.023 | 0.201 | 0.663 |
| Lead time 31+ days | 300 | 50.7% | 0.444 | −0.063 | 0.228 | 0.687 |
| October (dry) | 2,186 | 22.2% | 0.219 | −0.004 | 0.162 | 0.649 |
| November | 1,878 | 28.9% | 0.272 | −0.017 | 0.189 | 0.668 |
| December | 1,643 | 29.2% | 0.278 | −0.014 | 0.190 | 0.674 |
| Rainy (Nov–Dec) | 3,521 | 29.1% | 0.275 | −0.016 | 0.189 | 0.671 |
| Nearby (<5 km) | 2,419 | 24.1% | 0.218 | −0.022 | 0.170 | 0.665 |
| Moderate (5–15 km) | 2,231 | 25.2% | 0.253 | +0.001 | 0.174 | 0.662 |
| Far (>15 km) | 1,057 | 34.5% | 0.335 | −0.011 | 0.209 | 0.656 |
| Prior no-shows: 0 | 2,483 | 20.0% | 0.190 | −0.010 | 0.153 | 0.632 |
| Prior no-shows: 1 | 1,686 | 25.7% | 0.245 | −0.013 | 0.180 | 0.642 |
| Prior no-shows: 2 | 861 | 34.1% | 0.315 | −0.026 | 0.215 | 0.618 |
| Prior no-shows: 3+ | 677 | 41.9% | 0.429 | +0.010 | 0.222 | 0.663 |
| No SMS sent | 1,829 | 30.1% | 0.302 | +0.001 | 0.190 | 0.679 |
| SMS sent | 3,878 | 24.7% | 0.230 | −0.017 | 0.174 | 0.660 |

Key findings:

- **Long lead times are the biggest miss.** Appointments booked 31+ days ahead had a 50.7% no-show rate, but the model predicted 0.444 on average (error −0.063). Bookings 15–30 days ahead were also under-predicted (−0.023). These are exactly the patients a reminder is meant to reach.
- **Child immunization is under-predicted** (−0.040) in a small slice (n = 155), while antenatal is slightly over-predicted (+0.028).
- **The rainy months are under-predicted**: November −0.017 and December −0.014, versus −0.004 in dry October. This is why expected attendance (4,261) sits slightly above observed attendance (4,198).
- **Risk rises steeply with history and distance**: 20.0% with no prior no-shows vs 41.9% with 3+; 34.5% for patients travelling more than 15 km vs 24.1% for nearby patients.
- **Discrimination within slices is modest** (ROC-AUC 0.61–0.69), so the score is best used to rank lists and estimate counts, not to judge individuals.

![Error analysis](reports/error_analysis.png)

### SMS reminder policy

Two rule families were swept over τ ∈ {0.20, 0.25, 0.30, 0.35, 0.40, 0.45}:

- **Rule A** — send a targeted SMS if p̂ ≥ τ **and no SMS has been sent yet**. Recall = share of no-shows among the 1,829 appointments with no SMS (550 no-shows) that the rule flags.
- **Rule B** — send a targeted (repeat) SMS to every appointment with p̂ ≥ τ, regardless of prior SMS. Recall = share of all 1,509 test no-shows flagged.

"Per week" divides by 76 clinic days ÷ 6 operating days per week = **12.67 clinic weeks**.

| Rule | τ | Messages | Per week | % of appointments | Precision | Recall | Lift vs pool |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0.20 | 1,449 | 114.4 | 25.4% | 34.0% | 89.5% | 1.13× |
| A | 0.25 | 1,053 | 83.1 | 18.5% | 38.3% | 73.3% | 1.27× |
| **A** | **0.30** | **756** | **59.7** | **13.2%** | **43.5%** | **59.8%** | **1.45×** |
| A | 0.35 | 504 | 39.8 | 8.8% | 47.8% | 43.8% | 1.59× |
| A | 0.40 | 353 | 27.9 | 6.2% | 51.6% | 33.1% | 1.71× |
| A | 0.45 | 245 | 19.3 | 4.3% | 58.4% | 26.0% | 1.94× |
| B | 0.20 | 3,423 | 270.2 | 60.0% | 33.3% | 75.5% | 1.26× |
| B | 0.25 | 2,352 | 185.7 | 41.2% | 38.5% | 60.0% | 1.46× |
| B | 0.30 | 1,609 | 127.0 | 28.2% | 43.3% | 46.2% | 1.64× |
| B | 0.35 | 1,061 | 83.8 | 18.6% | 47.3% | 33.3% | 1.79× |
| B | 0.40 | 701 | 55.3 | 12.3% | 50.1% | 23.3% | 1.89× |
| B | 0.45 | 458 | 36.2 | 8.0% | 55.9% | 17.0% | 2.11× |

**Recommended operating rule: send a targeted SMS if p̂ ≥ 0.30 and no SMS has been sent yet.**

- **Workload a small clinic can absorb:** 756 messages over the test period, about **60 per week** or **10 per clinic day** — roughly 13% of appointments.
- **Well targeted:** 43.5% of flagged appointments were actual no-shows, **1.45×** the 30.1% no-show rate among appointments with no SMS.
- **Catches most reachable no-shows:** 329 of the 550 no-shows among un-reminded appointments (**59.8%**).
- **Why not lower?** At τ = 0.25 the rule sends 83 messages a week to reach 73.3% recall, but precision drops to 38.3%; at τ = 0.20 it messages 79% of all un-reminded appointments (1,449 of 1,829), which is close to blanket messaging.
- **Why not higher?** Moving to τ = 0.35 saves about 20 messages a week but loses 16 points of recall (59.8% → 43.8%). If SMS budget is tight, τ = 0.35 is the fallback.
- **Why Rule A over Rule B?** At the same precision (~43%), Rule A sends 756 messages while Rule B sends 1,609, because Rule B re-messages patients who already received an SMS. Rule B is worth revisiting only if a repeat reminder is shown to help.

![Reminder policy sweep](reports/reminder_policy.png)

> **Targeting, not causation.** This analysis shows *who* would be messaged and how concentrated no-shows are in that group. It does **not** estimate how many no-shows a reminder would prevent: in the synthetic data, as in most clinic records, reminders were not randomly assigned. Measuring prevented no-shows needs a small pilot (for example, randomly assigning the extra SMS within the flagged group).

---

## Results 3 — Cautious overbooking simulation

Script: [`src/overbooking_sim.py`](src/overbooking_sim.py) · Table: [`reports/overbooking_simulation.csv`](reports/overbooking_simulation.csv)

**Design.** Overbooking is decided **per clinician per day**, because each clinician has their own slot grid (278 clinician-days across the 76 test days). For each clinician-day, extra slots are added only if expected utilization Σ(1 − p̂) / capacity is below a threshold, and the number added is min(cap, floor(capacity − expected attendance)), so extra bookings never exceed the slots the model expects to be empty. Every policy is evaluated against **observed attendance**, not booked volume.

**Two attendance scenarios for the extra bookings:**

- **Worst case** — every extra booking shows up.
- **Expected** — extra bookings show at that clinician-day's predicted show rate (expected attendance ÷ booked).

| Policy | Extra slots | Idle slots reduced (worst / expected) | Overflow days / visits (worst case) | Mean utilization, worst case | Mean utilization, expected |
|---|---:|---:|---:|---:|---:|
| Baseline (no overbooking) | 0 | 0 / 0.0 | 0 / 0 | 57.1% | 57.1% |
| Cap 1, expected util. < 80% | 277 | 277 / 204.9 | 0 / 0 | 61.6% | 60.3% |
| Cap 2, expected util. < 80% | 554 | 554 / 409.8 | 0 / 0 | 66.1% | 63.6% |
| **Cap 1, expected util. < 85%** | **278** | **278 / 205.7** | **0 / 0** | **61.6%** | **60.3%** |
| Cap 2, expected util. < 85% | 556 | 556 / 411.4 | 0 / 0 | 66.1% | 63.6% |

Baseline idle slots: **2,918** across the test period. The 80% and 85% thresholds give almost identical results because expected utilization exceeded 80% on only 1 of 278 clinician-days (maximum 81.2%). Stricter thresholds (60%, 65%, 70%) are in the CSV for comparison; they add fewer slots and reduce fewer idle slots.

**Recommended: add 1 extra slot per clinician-day when expected utilization is below 85%.**

- Utilization rises from **57.1%** to **60.3%** (expected) or **61.6%** (worst case), filling 205.7–278 of the 2,918 idle slots.
- **No overflow** in either scenario: 0 overflow days and 0 overflow visits, even if every extra patient shows.
- Cap 2 roughly doubles the gain (utilization 63.6% expected / 66.1% worst case) with no overflow *in this synthetic window*, but it leaves no margin: the smallest observed headroom on any clinician-day was exactly **2** unfilled slots. Cap 1 keeps one slot of buffer, which is the cautious choice until the rule is checked on real data.
- No-shows leave a lot of capacity unused (57% observed utilization against 78% booked), so even cautious overbooking only recovers part of the gap. Reducing no-shows with reminders is the complementary lever.

![Overbooking simulation](reports/overbooking_simulation.png)

### Caveats on these results

- **The 0 overflow days at caps 1 and 2 follow from how the data was built.** Bookings never exceed capacity, and after observed attendance every one of the 278 test clinician-days still had at least **2** unfilled slots (the smallest headroom was exactly 2, on 1 clinician-day). So even if every extra booking shows up, adding 1 or 2 extra bookings per clinician-day cannot overflow. The zero-overflow result is not evidence that the rule is safe in general.
- **Higher caps do overflow.** Rerunning the same simulation with caps of 3 to 6, at the recommended 85% expected-utilization threshold, overflow first appears at **cap 3**:

  | Cap per clinician-day | Extra slots | Idle slots reduced (worst / expected) | Overflow days, worst case (visits) | Overflow days, expected (visits) | Mean utilization, worst / expected |
  |---:|---:|---:|---:|---:|---:|
  | 1 (recommended) | 278 | 278 / 205.7 | 0 (0) | 0 (0) | 61.6% / 60.3% |
  | 2 | 556 | 556 / 411.4 | 0 (0) | 0 (0) | 66.1% / 63.6% |
  | 3 | 834 | 833 / 617.1 | 1 (1) | 1 (0.06) | 70.6% / 66.8% |
  | 4 | 1,112 | 1,108 / 821.9 | 3 (4) | 2 (0.96) | 75.1% / 70.0% |
  | 5 | 1,388 | 1,380 / 1,024.6 | 5 (8) | 4 (2.54) | 79.5% / 73.2% |
  | 6 | 1,654 | 1,638 / 1,219.3 | 10 (16) | 4 (4.96) | 83.5% / 76.1% |

- **Settings were chosen on the test window.** The reminder threshold (0.30, Rule A) and the overbooking policy (cap 1, expected utilization below 85%) were picked by comparing rules on the October–December 2025 test data, and the results above are reported on that same data. They may look somewhat better than they would on a fresh period.
- **History features are counted by appointment date.** `prior_visits` and `prior_no_shows` count the patient's earlier appointments in appointment-date order. For 12.2% of rows (2,878 of 23,565), that includes at least one visit that had not happened yet when the appointment was booked. This fits scoring the day before clinic, not scoring at the moment of booking. Retraining logistic regression with history counted only up to booking time barely changed the test results (ROC-AUC 0.6696 vs 0.6697).
- **The train/test split is by appointment date, not booking date.** 749 of the 5,707 test appointments (October–December) were booked before 1 October 2025.

> Overbooking affects patients' waiting time. Any real rollout should be agreed with clinicians and patients, capped, monitored for overflow and waits, and stopped if overflow appears.

---

## Dashboard

`streamlit run src/app.py` opens three tabs:

1. **Risk & utilization** — date-range and risk-threshold filters, daily and weekly utilization, and the appointment risk list.
2. **Reminder policy** — error-analysis table, threshold sweep, and the recommended rule.
3. **Overbooking simulation** — policy comparison table and chart.

---

## How a small clinic could use it

1. **The day before clinic**, score tomorrow's list and send a targeted SMS to appointments with p̂ ≥ 0.30 that have not received an SMS yet (about 10 messages per clinic day).
2. **Capacity planning** — for each clinician-day, if expected utilization is below 85%, consider **one** extra booking; never more than the expected gap to capacity. If expected attendance is already near capacity, do not overbook.
3. **Do not treat the score as a decision to cancel or refuse a booking.** It is a planning aid. Thresholds should be chosen against the cost of an idle slot versus the cost of a double-booked clinician, and reviewed with clinic staff.
4. **Pilot before scaling.** Randomly assign the extra SMS within the flagged group to measure how many no-shows reminders actually prevent.
5. **Retrain on a schedule** (for example quarterly) with a time-based holdout, and watch calibration, not only AUC. Long-lead-time and rainy-season under-prediction would show up first in Brier score and in Σ(1 − p̂) versus actual attendance.

---

## Assumptions and limitations

- **Synthetic data.** Patterns were built in (lead time, reminders, distance, rains, prior no-shows). Recovering them is a pipeline check, not evidence that the same AUC would appear in a live Harare clinic. The zero-overflow result depends on this clinic's booking levels.
- **No-show is a messy label in real life.** "Did not attend" can mix true no-shows, late cancellations, and data-entry errors. This project uses a clean binary flag.
- **Reminders are not a randomized intervention here.** Patients who receive an SMS are a selected group (almost all non-same-day bookings). The reminder coefficient should not be read as the causal effect of rolling out SMS, and the reminder policy reports targeting quality only.
- **Overbooking assumes extra bookings behave like existing ones** and ignores waiting time, walk-ins, and staffing changes.
- **Closed on public holidays**, so the holiday flag itself is unused; only holiday-adjacent days appear.
- **Four clinicians, one year, one site.** No multi-site transfer, no staffing sick leave, no walk-in demand overflowing the bookable grid.
- **Modest discrimination (ROC-AUC 0.67).** That is typical of no-show models and still useful for ranking reminder lists and for expected-count planning, but it will mis-rank many individual patients.
- **Under-prediction for long lead times and rainy months.** A production system would need monitoring and possibly a non-linear lead-time term or recalibration.
- **Fairness and sensitive attributes.** Age, sex, and payment type are in the feature set because they often arrive in clinic systems and they affect case mix. A later step should check whether scores systematically over- or under-state risk for subgroups, and whether those features are necessary for the operational use case.

---

## Repository layout

```
clinic-noshow/
├── data/
│   ├── raw/          synthetic appointments, capacity calendar, holidays, DGP truth
│   └── processed/    train split, scored test set, daily/weekly utilization
├── models/           fitted logistic regression and gradient boosting pipelines
├── notebooks/        01_eda_baseline.ipynb — EDA and baseline walk-through
├── reports/          metrics, charts, error analysis, reminder policy, overbooking results
├── src/
│   ├── generate_synthetic.py   synthetic Harare clinic data
│   ├── train_baseline.py       baseline models, scoring, utilization
│   ├── reminder_policy.py      error analysis + SMS reminder policy sweep
│   ├── overbooking_sim.py      cautious overbooking simulation
│   └── app.py                  Streamlit dashboard
├── tests/            test_pipeline.py — smoke and invariant tests
├── requirements.txt
└── README.md
```

## Next steps

- Rerun the pipeline on the public Kaggle Vitória no-show file and write a short "what transfers / what does not" note.
- Recalibrate or add a non-linear lead-time term to fix the 31+ day under-prediction.
- Add a subgroup fairness check before any operational use.
