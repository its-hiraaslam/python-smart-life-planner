<p align="center">
  <img src="assets/banner.svg" alt="Smart Life Planner Banner" width="100%">
</p>

# Smart Life Planner - Pakistan Trip Planner & Monthly Budget Manager

## 1. Project Overview

Smart Life Planner is a Python application (console menu **and** Flask web interface) that helps individuals, families and groups in Pakistan plan trips within a budget and manage their monthly money. **All travel costs are estimates, not guaranteed market prices.**

**Objectives:** calculate trip costs, check feasibility, suggest *verified* alternatives, generate day-wise itineraries, prepare for disruptions, stress-test budgets, track monthly spending and savings, and produce PDF reports.

**Target users:** students, families, friend groups and travellers planning budget trips; anyone managing a household or personal monthly budget.

<p align="center"><img src="assets/overview.svg" alt="Feature overview" width="100%"></p>

| Item | Type | Purpose |
|---|---|---|
| Pakistan Trip Planner | Main module 1 | Budget-based trip planning, optimization, modification, itinerary, PDF |
| Monthly Budget Manager | Main module 2 (separate) | Planned vs actual spending, savings, overspending, PDF |
| Travel Emergency Support | Extra feature 1 (inside Trip Planner) | Simulated disruption costs and recovery options |
| Budget Stress Test | Extra feature 2 (inside Trip Planner) | Tests whether the trip budget survives unexpected costs |

## 2. Main Features

1. **Pakistan Trip Planner** - 9 destinations stored in `data/destinations.json`; transport, rooms (ceil), accommodation (0 for zero nights), food, activities, 10% emergency allowance, total, per person, remaining/shortage; Within / Exactly Within / Over Budget; verified alternatives (budget increase, fewer travellers, shorter trip, other destination, cheaper category, transport or accommodation); modify, review, confirm or cancel; day-wise itinerary.
2. **Monthly Budget Manager** - Home & Kitchen and Personal Finance budgets, custom categories, add/edit/delete categories and expenses, planned vs actual, remaining, overspending, savings and savings %, JSON save/load, CSV export, PDF report.
3. **Travel Emergency Support** *(inside Trip Planner)* - simulate road blockage (1/2/3 days), snowfall, landslide or a custom emergency; additional accommodation, food, transport and other costs; updated cost and shortage; recovery tips. **Simulation only: the app has no live road data and never says a road is open, closed or safe.** Partner deals appear only if a verified deal is configured in `data/partner_deals.json` (none are included).
4. **Budget Stress Test** *(inside Trip Planner)* - combine hotel, food and transport increases, emergencies, longer stay, road-blockage stay and custom costs. Results: **Safe Within Budget**, **Budget at Risk** (remaining under 5% of budget, including exactly PKR 0 left) or **Over Budget**, always computed from real numbers. It reuses the same `TripCostCalculator`.

## 3. Folder Structure

```text
python-smart-life-planner/
├── main.py                  # console application
├── app.py                   # Flask backend
├── requirements.txt  .gitignore  README.md  TEST_RESULTS.txt
├── config/developer.json
├── models/        destination.py expense.py trip.py budget.py
├── services/      trip_planner.py trip_calculator.py feasibility_checker.py trip_optimizer.py
│                  disruption_recovery.py budget_stress_test.py budget_manager.py report_generator.py
├── utils/         validators.py calculations.py data_manager.py
├── pdf/           pdf_generator.py
├── data/          destinations.json trips.json budgets.json partner_deals.json
├── templates/     index.html          # the web application page
├── static/        css/style.css  js/app.js  images/ (screenshots)
├── assets/        banner.svg overview.svg *_flow.svg uml_diagram.svg
├── reports/       .gitkeep
└── tests/         test_trip_planner.py test_trip_calculator.py test_feasibility_checker.py
                   test_trip_optimizer.py test_disruption_recovery.py test_budget_stress_test.py
                   test_budget_manager.py test_validators.py test_data_manager.py
                   test_pdf_generator.py test_console.py test_web.py conftest.py
```

## 4. Pakistan Trip Planner

**Inputs:** budget (PKR), travellers (1-50), departure city, destination, days (1-30), nights (0 to days), travel category (Budget 0.7 / Standard 1.0 / Premium 1.8), transportation (Bus 0.8 / Van 1.0 / Private Car 1.6), accommodation (Guest House 0.8 / Hotel 1.0 / Resort 1.6), destination category filter. Departure city is recorded and shown on the itinerary and PDF; cost estimates are per destination.

**Calculation rules:** transport = per-person cost x multiplier x travellers; rooms = ceil(travellers / room capacity); accommodation = room cost x multipliers x rooms x nights; food = per-person/day x multiplier x travellers x days; activities = per person x travellers; emergency = 10% of the subtotal; total = subtotal + emergency; per person = total / travellers.

**Validation:** non-numeric, zero or negative values, nights greater than days, traveller and duration limits, unknown destination or option. Validation is done on the backend.

<p align="center"><img src="assets/trip_planner_flow.svg" alt="Trip planner flow" width="100%"></p>

| Class | Method | Description |
|---|---|---|
| `TripPlanner` | `plan()` | Validates inputs, calculates costs, status |
| `TripPlanner` | `propose()` | Builds a pending (unconfirmed) modified plan |
| `TripPlanner` | `confirm()` | Promotes pending plan to confirmed with unique ID |
| `TripPlanner` | `cancel()` | Discards pending plan |
| `TripPlanner` | `itinerary()` | Day-wise itinerary for the days/nights |
| `TripCostCalculator` | `calculate()` | All trip cost components (single source of truth) |
| `TripFeasibilityChecker` | `check()` | Within / Exactly Within / Over Budget, remaining, shortage |
| `TripOptimizer` | `alternatives()` | Recalculated, verified-affordable alternatives, ranked |

**Expected result:** 4 travellers, 3 days, 2 nights, Murree, Standard = **PKR 57,200** (PKR 14,300 per person).

## 5. Monthly Budget Manager

**Categories:** Home & Kitchen (Grocery, Electricity, Gas, Water, Internet, Rent, Kitchen supplies, Medical, Transportation, Emergency savings, Other) and Personal Finance (Personal care, Fitness, Health, Shopping, Clothing, Food, Transportation, Education, Entertainment, Investments & savings, Other), plus custom categories.

**Validation:** amounts must be positive (planned amounts may be 0), no duplicate or blank categories, unknown categories/IDs rejected, categories with expenses cannot be deleted.

<p align="center"><img src="assets/monthly_budget_flow.svg" alt="Monthly budget flow" width="100%"></p>

| Class | Method | Description |
|---|---|---|
| `MonthlyBudget` | `add_category()` | Custom category |
| `MonthlyBudget` | `set_planned()` | Planned amount |
| `MonthlyBudget` | `delete_category()` | Remove category |
| `MonthlyBudget` | `add_expense()` | Record expense with unique ID |
| `MonthlyBudget` | `update_expense()` | Edit expense |
| `MonthlyBudget` | `delete_expense()` | Delete expense |
| `MonthlyBudget` | `by_category()` | defaultdict grouping |
| `MonthlyBudget` | `actual_totals()` | Counter totals |
| `MonthlyBudget` | `overspent()` | Overspent categories |
| `MonthlyBudget` | `summary()` | Planned, actual, remaining, savings, % |
| `MonthlyBudget` | `unallocated()` | Total minus planned |
| `MonthlyBudgetManager` | `save()` | JSON save (replaces same month/type) |
| `MonthlyBudgetManager` | `load_all()` | Safe load, skips corrupted records |
| `MonthlyBudgetManager` | `export_csv()` | CSV export of expenses |

**Expected result:** budget 50,000 with expenses 12,000 + 20,000 gives savings 18,000 (36.0%).

## 6. Trip Disruption Recovery Planner (shown as "Travel Emergency Support")

**Problem:** road blockages, landslides, snowfall or delays in Northern Pakistan can force extra nights and unplanned spending. **Inputs:** scenario, additional stay days, extra hotel cost per night, extra food per person per day, extra transport, other costs. **Calculations:** extra accommodation = hotel x rooms x days; extra food = food x travellers x days; total additional; updated cost; remaining or shortage. **Recommendations** are computed from app data: cheaper guest house saving, 25% food saving, skipping activities, emergency reserve coverage, and verified partner deals only if configured.

<p align="center"><img src="assets/disruption_recovery_flow.svg" alt="Disruption flow" width="100%"></p>

| Class | Method | Description |
|---|---|---|
| `DisruptionRecoveryPlanner` | `simulate()` | Extra costs, updated cost, reserve check, recommendations |

**Implemented example (from the real run in section 12):** Murree trip, 2-day blockage, hotel PKR 3,000/night, food PKR 1,000/person/day gives additional cost PKR 20,000 and updated cost PKR 77,200.

## 7. Budget Stress Test

**Purpose:** show financial risk before travelling. **Scenarios:** hotel, food or transport price increase, emergency expense, longer trip, road-blockage stay, custom expense, or any combination. **Result labels:** Safe Within Budget, Budget at Risk, Over Budget (plus an "exactly within budget" flag when PKR 0 remains). Brief example: budget 50,000, cost 42,000, extra 8,000 gives updated 50,000, remaining 0 (verified by `test_example_from_brief`).

<p align="center"><img src="assets/budget_stress_test_flow.svg" alt="Stress test flow" width="100%"></p>

| Class | Method | Description |
|---|---|---|
| `BudgetStressTest` | `run()` | Stressed cost and status |
| `BudgetStressTest` | `run_preset()` | Combines predefined scenarios |
| `BudgetStressTest` | `reset()` | Default zero inputs |

## 8. UML Class Diagram

Generated from the real classes in the code (methods are read from the classes themselves). `TripPlanner`, `TripOptimizer` and the extra features all reuse `TripCostCalculator`; `MonthlyBudgetManager` persists `MonthlyBudget`; `PDFReportGenerator` renders both report types.

<p align="center"><img src="assets/uml_diagram.svg" alt="UML class diagram" width="100%"></p>

## 9. Key Concepts and Techniques Used

| Concept | Where it is used |
|---|---|
| Variables, data types, constants | `utils/calculations.py` (multipliers, `EMERGENCY_PCT`), `validators.py` limits |
| Conditions and loops | feasibility status, optimizer search loops, console menus |
| Functions / reusable calculations | `fmt_pkr`, `ceil_div`, validators |
| OOP: classes, objects, encapsulation | services, `MonthlyBudget`, frozen dataclass `Destination` |
| Collections | `Counter` (actual totals), `defaultdict` (expenses by category), `deque` (recent activity), `namedtuple` (`Summary`), lists, dicts, sets/tuples |
| JSON and CSV | `data_manager.py`, `budget_manager.export_csv` |
| Validation and exceptions | `ValueError` with clear messages; HTTP 400 in Flask |
| File handling | atomic JSON writes, missing/corrupted file recovery |
| ReportLab | `pdf/pdf_generator.py` |
| Pytest | parametrize, fixtures, `tmp_path` |
| Flask, HTML, CSS, JavaScript | `app.py`, `templates/index.html`, `static/` (Chart.js for charts) |

## 10. Installation and How to Run

Requires **Python 3.10+**.

```bash
pip install -r requirements.txt        # pytest, reportlab, flask
python main.py                         # console app  (python3 main.py / py main.py on Windows)
python app.py                          # web app -> http://127.0.0.1:5000
python -m pytest                       # tests (py -m pytest on Windows)
```

Edit `config/developer.json` with your own name, GitHub username and publishable email; they appear in every PDF footer. PDFs are generated only after you confirm (console: answer `y`; web: Reports & PDF page). Files are saved in `reports/`. The web charts load Chart.js from a CDN, so they need an internet connection.

## 11. Sample Execution (actual output)

**Successful trip plan**
```text
Destinations: Murree, Nathiagali, Swat, Kalam, Hunza, Skardu, Naran, Lahore, Islamabad
Budget PKR: Travellers: Days: Nights: Destination: Departure city: Category (Budget/Standard/Premium) [Standard]: Transport (Bus/Van/Private Car) [Van]: Accommodation (Guest House/Hotel/Resort) [Hotel]: 
(All costs are ESTIMATES, not live prices)
  transportation PKR 6,000
  accommodation  PKR 24,000
  food           PKR 18,000
  activities     PKR 4,000
  emergency      PKR 5,200
  total          PKR 57,200
  per_person     PKR 14,300
  Rooms: 2 | Status: Within Budget | Remaining: PKR 42,800 | Shortage: PKR 0
Confirm this plan? (y/n): Plan confirmed and saved. ID: Tea078b4c

Goodbye!
```
**Invalid input, then an over-budget trip with verified alternatives**
```text
Destinations: Murree, Nathiagali, Swat, Kalam, Hunza, Skardu, Naran, Lahore, Islamabad
Budget PKR: Travellers: Days: Nights: Destination: Departure city: Category (Budget/Standard/Premium) [Standard]: Transport (Bus/Van/Private Car) [Van]: Accommodation (Guest House/Hotel/Resort) [Hotel]: Error: Budget must be greater than zero
Budget PKR: Travellers: Days: Nights: Destination: Departure city: Category (Budget/Standard/Premium) [Standard]: Transport (Bus/Van/Private Car) [Van]: Accommodation (Guest House/Hotel/Resort) [Hotel]: 
(All costs are ESTIMATES, not live prices)
  transportation PKR 32,000
  accommodation  PKR 72,000
  food           PKR 38,000
  activities     PKR 14,000
  emergency      PKR 15,600
  total          PKR 171,600
  per_person     PKR 42,900
  Rooms: 2 | Status: Over Budget | Remaining: PKR 0 | Shortage: PKR 71,600
Minimum budget needed: PKR 171,600 (increase by PKR 71,600)
 - Reduce duration: Skardu, 4 people, 1d/1n, Standard/Van/Hotel = PKR 78,760
 - Reduce travellers: Skardu, 2 people, 5d/4n, Standard/Van/Hotel = PKR 85,800
 - Reduce travellers: Skardu, 1 people, 5d/4n, Standard/Van/Hotel = PKR 62,700
 - Change destination: Murree, 4 people, 5d/4n, Standard/Van/Hotel = PKR 96,800
Confirm this plan? (y/n): Not confirmed; previous confirmed plan unchanged.

Goodbye!
```
**Travel Emergency Support (simulated)**
```text
ra transport: Other emergency expenses: SIMULATED scenario (not live road information)
  total_additional: PKR 20,000
  updated_cost: PKR 77,200
  remaining: PKR 22,800
  shortage: PKR 0
 - No verified partner offers are configured; showing app-based alternatives only.
 - Choose lower-cost local meals: a 25% cut saves about PKR 2,000
 - Skip optional activities: frees up to PKR 4,000
 - Emergency reserve PKR 5,200: short by PKR 14,800

Goodbye!
```
**Budget Stress Test**
```text
Scenarios: hotel, food, transport, emergency, duration, roadblock, custom
Choose (comma separated): Percentage increase [20]: Additional stay days [2]: Emergency amount [5000]: Custom expense [0]: Original PKR 57,200 | Extra PKR 8,400 | Updated PKR 65,600
Remaining PKR 34,400 | Shortage PKR 0 | Safe Within Budget
Suggested reserve PKR 8,580

Goodbye!
```
**Monthly budget summary**
```text
Planned PKR 15,000 | Actual PKR 48,000 | Remaining PKR 32,000 | Savings PKR 32,000 (40.0%) | Unallocated PKR 65,000
Overspent: Grocery, Rent

Goodbye!
```

## 12. Test Cases and Results

**Actual Pytest summary:** `110 passed in 0.36s` (full output in `TEST_RESULTS.txt`).

#### Trip Planner

| # | Scenario | Input | Expected Result | Actual Result |
|---|---|---|---|---|
| 1 | Valid plan | 4 people, 3d/2n, Murree, PKR 100,000 | Within Budget, PKR 57,200 | Passed (1/1) |
| 2 | Full cost breakdown | 4 people, 3d/2n Murree Standard | 6,000 / 24,000 / 18,000 / 4,000 / 5,200 = 57,200; 14,300 pp | Passed (1/1) |
| 3 | Zero-night trip | nights = 0 | Accommodation PKR 0 | Passed (1/1) |
| 4 | Rooms by capacity | 1, 2, 3, 5, 50 travellers | 1, 1, 2, 3, 25 rooms | Passed (5/5) |
| 5 | Invalid budget/travellers/days/nights | empty, 0, text, negative, nights>days, limits | ValueError each | Passed (12/12) |
| 6 | Exact / ±PKR 1 boundary | budget 57,200 / 57,201 / 57,199 | Exactly / Within / Over Budget | Passed (3/3) |
| 7 | Emergency allowance | budget = total - emergency | Over Budget | Passed (1/1) |
| 8 | Cancelled change | propose then cancel | Confirmed plan unchanged | Passed (1/1) |
| 9 | Multi-parameter change | destination, travellers, days, nights, budget | Costs recalculated; confirm saves | Passed (1/1) |
| 10 | Unknown destination | 'Mars' | ValueError | Passed (1/1) |

#### Trip Optimization

| # | Scenario | Input | Expected Result | Actual Result |
|---|---|---|---|---|
| 1 | Budget increase | budget 50,000 vs 57,200 | Increase by 7,200 | Passed (1/1) |
| 2 | Verified alternatives | Skardu Premium, 120,000 | Every option recalculated and <= budget | Passed (1/1) |
| 3 | Reduce duration / travellers | 70,000 for 4 people, 5 days | Both option types present | Passed (1/1) |
| 4 | Destination change | Skardu, 100,000 | Murree offered | Passed (1/1) |
| 5 | Transport / accommodation change | Murree, 56,000 | Bus = 55,880; Guest House = 51,920 | Passed (1/1) |
| 6 | No match | budget 100 | No options | Passed (1/1) |
| 7 | Category filter | Historical Places | Only Lahore / Islamabad | Passed (1/1) |

#### Disruption Recovery

| # | Scenario | Input | Expected Result | Actual Result |
|---|---|---|---|---|
| 1 | 1/2/3-day blockage, snow, landslide | hotel 3,000, food 1,000 | Extra stay costs match formula | Passed (5/5) |
| 2 | Combined costs | +2,000 transport, +1,500 other | Total additional 13,500 | Passed (1/1) |
| 3 | Insufficient reserve | budget 60,000 | Shortage 17,200 | Passed (1/1) |
| 4 | No partner deals | deals = [] | No invented discount | Passed (1/1) |
| 5 | Partner deals | one verified, one not | Only verified shown | Passed (1/1) |
| 6 | Negative amounts | -1 in each field | ValueError | Passed (6/6) |

#### Budget Stress Test

| # | Scenario | Input | Expected Result | Actual Result |
|---|---|---|---|---|
| 1 | Hotel/food/transport increase | 10% / 50% / 20% | 2,400 / 9,000 / 1,200 | Passed (1/1) |
| 2 | Brief example | 42,000 cost, 8,000 extra, 50,000 budget | Updated 50,000, remaining 0, exactly within | Passed (1/1) |
| 3 | Multiple scenarios | all together | Sum of all additions | Passed (1/1) |
| 4 | Safe / At Risk / Over | varied budgets | Correct label from numbers | Passed (1/1) |
| 5 | Reset | reset() | All zero | Passed (1/1) |

#### Monthly Budget Manager

| # | Scenario | Input | Expected Result | Actual Result |
|---|---|---|---|---|
| 1 | Totals and overspending | 50,000 budget; Grocery 12,000 vs 10,000 | Savings 18,000 (36%), Grocery overspent | Passed (1/1) |
| 2 | Update / delete / missing | edit, delete, id 99 | Works; ValueError for 99 | Passed (1/1) |
| 3 | Custom categories | duplicate, blank, negative | Rejected | Passed (1/1) |
| 4 | Invalid amounts | 0, -5, abc, empty | Rejected | Passed (4/4) |
| 5 | Empty / zero savings | no expenses; all spent | 100% then 0 savings | Passed (1/1) |

#### Data Persistence

| # | Scenario | Input | Expected Result | Actual Result |
|---|---|---|---|---|
| 1 | Missing/empty/corrupted JSON | bad files | Default returned | Passed (1/1) |
| 2 | Save/load JSON, CSV export | budget with expense | Round-trips | Passed (1/1) |
| 3 | Corrupted budgets | '{bad' | Empty list, no crash | Passed (1/1) |
| 4 | Atomic overwrite | save twice | Latest value | Passed (1/1) |

#### PDF Generation

| # | Scenario | Input | Expected Result | Actual Result |
|---|---|---|---|---|
| 1 | PDF before confirmation | None | ValueError | Passed (1/1) |
| 2 | Trip PDF | confirmed plan | Total, status, GitHub, email; unique names; folder created | Passed (1/1) |
| 3 | Footer on every page | 150-line itinerary | Footer count = page count | Passed (1/1) |
| 4 | Monthly PDF | budget with overspend | Category rows and savings % | Passed (1/1) |
| 5 | Disruption section | simulated result | 'SIMULATED' label | Passed (1/1) |

## 13. Screenshots and Visualizations

Screenshots of the working web application (taken in a headless browser without internet, so Chart.js charts are blank here; they render when online):

| Dashboard | Trip Planner | Mobile |
|---|---|---|
| <img src="static/images/screenshot_dashboard.png" width="300"> | <img src="static/images/screenshot_trip_planner.png" width="300"> | <img src="static/images/screenshot_mobile.png" width="150"> |

## 14. Limitations

Costs are illustrative estimates. There is no live road, weather or hotel data. No partner discounts exist unless verified deals are added to `data/partner_deals.json`.

## 15. Author

- Name: *Your Name* (edit `config/developer.json`)
- GitHub: [hiraaslam-data](https://github.com/hiraaslam-data)
- Email: *your-email@example.com* (placeholder)
