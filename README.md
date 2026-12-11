<p align="center"><img src="assets/banner.svg" alt="Smart Life Planner banner" width="100%"></p>

<p align="center">
  <a href="https://its-hiraaslam.github.io/python-smart-life-planner/"><img src="assets/preview_button.svg" alt="Open the live HTML preview" width="420"></a>
</p>

<p align="center">
  <a href="https://its-hiraaslam.github.io/python-smart-life-planner/"><b>Live Preview</b></a> ·
  <a href="https://its-hiraaslam.github.io/python-smart-life-planner/#trip">Trip Planner</a> ·
  <a href="https://its-hiraaslam.github.io/python-smart-life-planner/#month">Monthly Budget</a> ·
  <a href="https://its-hiraaslam.github.io/python-smart-life-planner/#flow">Flowcharts</a>
</p>

<p align="center">
  <a href="https://its-hiraaslam.github.io/python-smart-life-planner/"><img src="static/images/screenshot_dashboard.png" alt="Dashboard of the HTML preview" width="90%"></a>
</p>

# Smart Life Planner: Pakistan Trip Planner & Monthly Budget Manager

## 1. Project Overview
Smart Life Planner is a Python application with a console menu and a Flask web interface. It helps people in Pakistan plan a trip within a budget and manage monthly money. **All travel costs are estimates, not live market prices.**

| Task | Main file | Topic |
|------|-----------|-------|
| [Pakistan Trip Planner](#3-pakistan-trip-planner) | `services/trip_planner.py` | Budget-based trip planning, alternatives, itinerary |
| [Monthly Budget Manager](#4-monthly-budget-manager) | `services/budget_manager.py`, `models/budget.py` | Planned vs actual spending and savings |
| [Travel Emergency Support](#5-travel-emergency-support) | `services/disruption_recovery.py` | Simulated disruption costs and recovery tips |
| [Budget Stress Test](#6-budget-stress-test) | `services/budget_stress_test.py` | Whether the trip budget survives extra costs |

<p align="center"><img src="assets/overview.svg" alt="Project overview cards" width="100%"></p>

<details>
<summary><b>More preview screenshots</b></summary>
<br>
<p align="center">
  <img src="static/images/screenshot_trip_planner.png" alt="Trip cost breakdown and itinerary" width="68%">
  <img src="static/images/screenshot_mobile.png" alt="Mobile view" width="24%">
</p>
</details>

## 2. Folder Structure
```text
python-smart-life-planner/
├── assets/
│   ├── banner.svg
│   ├── budget_stress_test_flow.svg
│   ├── disruption_recovery_flow.svg
│   ├── monthly_budget_flow.svg
│   ├── overview.svg
│   ├── preview_button.svg
│   ├── trip_planner_flow.svg
│   └── uml_diagram.svg
├── config/
│   └── developer.json
├── data/
│   ├── budgets.json
│   ├── destinations.json
│   ├── partner_deals.json
│   └── trips.json
├── models/
│   ├── __init__.py
│   ├── budget.py
│   ├── destination.py
│   ├── expense.py
│   └── trip.py
├── pdf/
│   ├── __init__.py
│   └── pdf_generator.py
├── reports/
│   └── .gitkeep
├── services/
│   ├── __init__.py
│   ├── budget_manager.py
│   ├── budget_stress_test.py
│   ├── disruption_recovery.py
│   ├── feasibility_checker.py
│   ├── report_generator.py
│   ├── trip_calculator.py
│   ├── trip_optimizer.py
│   └── trip_planner.py
├── static/
│   ├── css/
│   │   └── style.css
│   ├── images/
│   │   ├── screenshot_dashboard.png
│   │   ├── screenshot_mobile.png
│   │   └── screenshot_trip_planner.png
│   └── js/
│       └── app.js
├── templates/
│   └── index.html
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_budget_manager.py
│   ├── test_budget_stress_test.py
│   ├── test_console.py
│   ├── test_data_manager.py
│   ├── test_disruption_recovery.py
│   ├── test_feasibility_checker.py
│   ├── test_pdf_generator.py
│   ├── test_trip_calculator.py
│   ├── test_trip_optimizer.py
│   ├── test_trip_planner.py
│   ├── test_validators.py
│   └── test_web.py
├── utils/
│   ├── __init__.py
│   ├── calculations.py
│   ├── data_manager.py
│   └── validators.py
├── .gitignore
├── README.md
├── TEST_RESULTS.txt
├── app.py
├── index.html
├── main.py
└── requirements.txt
```

---

## 3. Pakistan Trip Planner

### Summary of Topic and Code
**Topic:** object-oriented trip budgeting. `TripPlanner` validates the inputs, `TripCostCalculator` prices the trip, `TripFeasibilityChecker` compares it with the budget and `TripOptimizer` suggests affordable changes.

### Rules
- 9 destinations are read from `data/destinations.json`.
- Travellers 1-50, days 1-30, nights from 0 up to the number of days.
- Category: Budget 0.7, Standard 1.0, Premium 1.8. Transport: Bus 0.8, Van 1.0, Private Car 1.6. Accommodation: Guest House 0.8, Hotel 1.0, Resort 1.6.
- Rooms = travellers ÷ room capacity, rounded up. Zero nights means zero accommodation cost.
- Emergency allowance = 10% of the subtotal.
- Status: **Within Budget**, **Exactly Within Budget** or **Over Budget**.
- A plan replaces the saved one only after it is confirmed.

### Program Flow
<p align="center"><img src="assets/trip_planner_flow.svg" alt="Trip planner flow chart" width="90%"></p>

### Code Methods Description
| Method / Section | Purpose |
|------------------|---------|
| `validate_trip()` | Checks budget, travellers, days and nights |
| `TripPlanner.plan()` | Builds a plan with costs and status |
| `TripPlanner.propose()` | Builds a changed plan that is not yet confirmed |
| `TripPlanner.confirm()` / `cancel()` | Saves the pending plan with a unique ID, or discards it |
| `TripPlanner.itinerary()` | Day-wise itinerary |
| `TripCostCalculator.calculate()` | All cost components |
| `TripFeasibilityChecker.check()` | Status, remaining amount and shortage |
| `TripOptimizer.alternatives()` | Recalculates changes and keeps only affordable ones, ranked |

### Input Validation
- Budget must be a finite number greater than zero.
- Travellers, days and nights must be whole numbers within their limits.
- The destination, category, transport and accommodation must be known values.
- The departure city cannot be blank. It appears on the itinerary and PDF but does not change the price.

### Expected Results
| Input | Result |
|-------|--------|
| Murree, 4 people, 3 days, 2 nights, Standard, budget 100,000 | Total **PKR 57,200**, PKR 14,300 per person, Within Budget |
| Same trip, budget 57,200 | Exactly Within Budget |
| Same trip, budget 57,199 | Over Budget by PKR 1 |
| Skardu, 4 people, 5 days, 4 nights, budget 100,000 | Over Budget by PKR 71,600, with alternatives |

---

## 4. Monthly Budget Manager

### Summary of Topic and Code
**Topic:** collections and file handling. `MonthlyBudget` holds categories and expenses. `MonthlyBudgetManager` saves budgets to JSON and exports expenses to CSV.

### Rules
- Two budget types: **Home & Kitchen** and **Personal Finance**, each with default categories.
- Custom categories are allowed; names must be unique.
- A category that has expenses cannot be deleted.
- Savings = total amount − actual spending.
- A category is overspent when actual spending is more than its planned amount.

### Program Flow
<p align="center"><img src="assets/monthly_budget_flow.svg" alt="Monthly budget flow chart" width="90%"></p>

### Code Methods Description
| Method / Section | Purpose |
|------------------|---------|
| `add_category()`, `set_planned()`, `delete_category()` | Manage categories and planned amounts |
| `add_expense()`, `update_expense()`, `delete_expense()` | Manage expenses with unique IDs |
| `by_category()` | Groups expenses with `defaultdict` |
| `actual_totals()` | Totals per category with `Counter` |
| `overspent()` | Lists overspent categories |
| `summary()` | Returns a `Summary` named tuple |
| `unallocated()` | Total minus planned |
| `MonthlyBudgetManager.save()`, `load_all()`, `export_csv()` | JSON storage and CSV export |
| `PDFReportGenerator.budget_report()` | Monthly PDF report |

### Input Validation
- Total and expense amounts must be finite numbers greater than zero.
- Planned amounts can be zero but not negative.
- Blank or duplicate categories, unknown categories and unknown expense IDs are rejected.
- Damaged records in `data/budgets.json` are skipped without crashing.

### Expected Results
| Input | Result |
|-------|--------|
| Total 50,000; expenses 12,000 and 20,000 | Savings **PKR 18,000 (36.0%)** |
| Grocery planned 10,000, spent 12,000 | Grocery listed as overspent |
| Total −5 | `Monthly amount must be greater than zero` |

---

## 5. Travel Emergency Support

### Summary of Topic and Code
**Topic:** scenario simulation. `DisruptionRecoveryPlanner.simulate()` adds the cost of a delay to a confirmed trip. **It is a simulation: there is no live road or weather data.**

### Rules
- Scenarios: road blockage (1, 2 or 3 days), snowfall delay (2), landslide delay (3), custom.
- Extra stay = hotel per night × rooms × days.
- Extra food = food per person per day × travellers × days.
- Total extra = stay + food + transport + other.
- Partner deals appear only when marked `verified` in `data/partner_deals.json`. None are included.

### Program Flow
<p align="center"><img src="assets/disruption_recovery_flow.svg" alt="Travel emergency support flow chart" width="90%"></p>

### Code Methods Description
| Method / Section | Purpose |
|------------------|---------|
| `SCENARIOS` | Scenario names and their extra days |
| `DisruptionRecoveryPlanner.simulate()` | Extra costs, updated cost, reserve check and recommendations |

### Input Validation
- A trip must be confirmed first.
- Days and amounts cannot be negative or non-numeric.
- Extra days are converted to a whole number.

### Expected Results
| Input (Murree trip, budget 100,000) | Result |
|-------|--------|
| 2-day blockage, hotel 3,000, food 1,000 | Extra **PKR 20,000**, updated cost PKR 77,200, remaining PKR 22,800 |
| Emergency reserve PKR 5,200 | Short by PKR 14,800 |

---

## 6. Budget Stress Test

### Summary of Topic and Code
**Topic:** risk testing with functions and constants. `BudgetStressTest` adds any combination of unexpected costs to a confirmed trip.

### Rules
- Scenarios: `hotel`, `food`, `transport`, `emergency`, `duration`, `roadblock`, `custom`.
- **Over Budget:** remaining amount is below zero.
- **Budget at Risk:** remaining amount is under 5% of the budget, including exactly zero.
- **Safe Within Budget:** every other case.
- Suggested reserve = 15% of the original trip cost.
- The console uses fixed extra-stay rates (hotel 3,000, food 1,000); the web page lets you enter them.

### Program Flow
<p align="center"><img src="assets/budget_stress_test_flow.svg" alt="Budget stress test flow chart" width="90%"></p>

### Code Methods Description
| Method / Section | Purpose |
|------------------|---------|
| `RISK_MARGIN`, `PRESET_NAMES` | The 5% limit and the scenario names |
| `BudgetStressTest.run()` | Calculates the stressed cost and status |
| `BudgetStressTest.run_preset()` | Combines the selected scenarios |
| `BudgetStressTest.reset()` | Returns all extras to zero |

### Input Validation
- A trip must be confirmed first.
- Values cannot be negative or non-numeric.
- Unknown scenario names are rejected.

### Expected Results
| Input (Murree trip) | Result |
|-------|--------|
| Budget 100,000; hotel and food +20% | Extra PKR 8,400, **Safe Within Budget** |
| Budget 60,000; emergency 1,000 | **Budget at Risk** |
| Budget 60,000; emergency 5,000 and food +20% | **Over Budget** by PKR 5,800 |

---

## 7. UML Diagram
A **class diagram** is used because the project is built from classes; it shows each class, its main members and which classes use or contain others.

<p align="center"><img src="assets/uml_diagram.svg" alt="Class diagram" width="100%"></p>

## 8. Concepts and Techniques Used
- **OOP:** service classes, `@dataclass` models (`Destination` is frozen)
- **Collections:** `Counter`, `defaultdict`, `deque`, `namedtuple`
- **Control flow:** conditions for feasibility, loops for the optimizer and menus
- **Validation and exceptions:** `ValueError` messages; HTTP 400 responses in Flask
- **Files:** JSON with atomic writes, CSV export
- **Reports:** PDF files with ReportLab
- **Web:** Flask, HTML, CSS, JavaScript
- **Testing:** Pytest with fixtures, parametrize and `tmp_path`

## 9. How to Run
**Requirements:** Python 3.10 or newer, with `flask`, `reportlab` and `pytest`.

```bash
git clone https://github.com/its-hiraaslam/python-smart-life-planner.git
cd python-smart-life-planner
pip install -r requirements.txt
```

| Purpose | Command | Alternatives |
|---------|---------|--------------|
| Console app | `python main.py` | `python3 main.py` or `py main.py` |
| Web app, then open `http://127.0.0.1:5000` | `python app.py` | `python3 app.py` or `py app.py` |
| Tests | `python -m pytest` | `python3 -m pytest` or `py -m pytest` |
| HTML preview | open `index.html` in a browser | no installation needed |

- Add your publishable email in `config/developer.json`; it appears in the PDF footer.
- Flask web charts load Chart.js from the internet.
- The web app reloads the last confirmed trip after a restart; the console app does not.
- The HTML preview runs the same formulas in JavaScript. It does not save data or create PDF or CSV files.

## 10. Sample Execution
Real console output. Menu lines are left out.

### Trip Planner: success
```text
Budget PKR: 100000
Travellers: 4
Days: 3
Nights: 2
Destination: Murree
Departure city: Lahore
Category (Budget/Standard/Premium) [Standard]:
Transport (Bus/Van/Private Car) [Van]:
Accommodation (Guest House/Hotel/Resort) [Hotel]:
(All costs are ESTIMATES, not live prices)
  transportation PKR 6,000
  accommodation  PKR 24,000
  food           PKR 18,000
  activities     PKR 4,000
  emergency      PKR 5,200
  total          PKR 57,200
  per_person     PKR 14,300
  Rooms: 2 | Status: Within Budget | Remaining: PKR 42,800 | Shortage: PKR 0
Confirm this plan? (y/n): y
Plan confirmed and saved. ID: Tdc624411
```

### Trip Planner: invalid input, then over budget
```text
Budget PKR: 0
Travellers: 4
Days: 3
Nights: 2
Destination: Murree
Departure city: Lahore
Category (Budget/Standard/Premium) [Standard]:
Transport (Bus/Van/Private Car) [Van]:
Accommodation (Guest House/Hotel/Resort) [Hotel]:
Error: Budget must be greater than zero
Budget PKR: 100000
Travellers: 4
Days: 5
Nights: 4
Destination: skardu
Departure city: Lahore
Category (Budget/Standard/Premium) [Standard]:
Transport (Bus/Van/Private Car) [Van]:
Accommodation (Guest House/Hotel/Resort) [Hotel]:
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
Confirm this plan? (y/n): n
Not confirmed; previous confirmed plan unchanged.
```

### Monthly Budget Manager: success
```text
Month (e.g. 2026-11): 2026-11
Type (Home & Kitchen/Personal Finance): Home & Kitchen
Total amount: 50000
Budget created.
Budget> 3
Category: Grocery
New planned amount: 10000
Budget> 5
Category: Grocery
Amount: 12000
Description: flour
Date: 2026-11-02
Expense ID 1
Budget> 5
Category: Rent
Amount: 20000
Description: rent
Date: 2026-11-01
Expense ID 2
Budget> 10
Planned PKR 10,000 | Actual PKR 32,000 | Remaining PKR 18,000 | Savings PKR 18,000 (36.0%) | Unallocated PKR 40,000
Overspent: Grocery, Rent
```

### Monthly Budget Manager: rejected inputs
```text
Month (e.g. 2026-11): 2026-11
Type (Home & Kitchen/Personal Finance): Home & Kitchen
Total amount: -5
Error: Monthly amount must be greater than zero
Total amount: 50000
Budget created.
Budget> 5
Category: Rent
Amount: abc
Description:
Date:
Error: Expense must be a number
Budget> 2
Category name: Rent
Planned amount: 0
Error: Duplicate category
Budget> 2
Category name:
Planned amount: 0
Error: Category name required
Budget> 7
Expense ID: 99
Error: Expense 99 not found
```

### Travel Emergency Support: success
```text
Trip> 4
Scenario: 2
Extra hotel cost per night: 3000
Extra food per person/day: 1000
Extra transport: 0
Other emergency expenses: 0
SIMULATED scenario (not live road information)
  total_additional: PKR 20,000
  updated_cost: PKR 77,200
  remaining: PKR 22,800
  shortage: PKR 0
 - No verified partner offers are configured; showing app-based alternatives only.
 - Choose lower-cost local meals: a 25% cut saves about PKR 2,000
 - Skip optional activities: frees up to PKR 4,000
 - Emergency reserve PKR 5,200: short by PKR 14,800
```

### Travel Emergency Support: no confirmed trip
```text
Trip> 4
Confirm a trip plan first.
```

### Budget Stress Test: safe
```text
Trip> 5
Scenarios: hotel, food, transport, emergency, duration, roadblock, custom
Choose (comma separated): hotel,food
Percentage increase [20]:
Additional stay days [2]:
Emergency amount [5000]:
Custom expense [0]:
Original PKR 57,200 | Extra PKR 8,400 | Updated PKR 65,600
Remaining PKR 34,400 | Shortage PKR 0 | Safe Within Budget
Suggested reserve PKR 8,580
```

### Budget Stress Test: over budget, then unknown scenario
```text
Trip> 5
Scenarios: hotel, food, transport, emergency, duration, roadblock, custom
Choose (comma separated): emergency,food
Percentage increase [20]:
Additional stay days [2]:
Emergency amount [5000]:
Custom expense [0]:
Original PKR 57,200 | Extra PKR 8,600 | Updated PKR 65,800
Remaining PKR 0 | Shortage PKR 5,800 | Over Budget
Suggested reserve PKR 8,580
 - Reduce optional activities
 - Choose a cheaper stay or food plan
 - Increase the budget or keep a larger reserve
Trip> 5
Scenarios: hotel, food, transport, emergency, duration, roadblock, custom
Choose (comma separated): meteor
Percentage increase [20]:
Additional stay days [2]:
Emergency amount [5000]:
Custom expense [0]:
Error: Unknown scenario: meteor
```

## 11. Test Cases
**119 tests passed** (full output in [TEST_RESULTS.txt](TEST_RESULTS.txt)).

### Pakistan Trip Planner
| # | Scenario | Inputs | Expected result |
|---|----------|--------|-----------------|
| 1 | Full cost breakdown | Murree, 4 people, 3d/2n | Total 57,200 |
| 2 | Zero-night trip | nights 0 | Accommodation 0 |
| 3 | Room count | 1, 2, 3, 5, 50 travellers | 1, 1, 2, 3, 25 rooms |
| 4 | Boundaries | total, total + 1, total − 1 | Exactly / Within / Over |
| 5 | Invalid trip inputs | empty, text, zero, negative, over limits | `ValueError` |
| 6 | Non-finite or fractional inputs | `nan`, `inf`, 2.9 travellers | `ValueError` |
| 7 | Unknown destination | `Mars` | `ValueError` |
| 8 | Cancel a change | propose, then cancel | Confirmed plan unchanged |
| 9 | Confirm a change | new destination and people | Costs recalculated and saved |
| 10 | Affordable alternatives | Skardu, Premium, 120,000 | Every option within budget |
| 11 | Transport and stay changes | Murree, 56,000 | Bus 55,880; Guest House 51,920 |
| 12 | Nothing affordable | budget 100 | No options |
| 13 | Category filter | Historical Places | Only Lahore or Islamabad |

### Monthly Budget Manager
| # | Scenario | Inputs | Expected result |
|---|----------|--------|-----------------|
| 1 | Totals | 50,000; expenses 12,000 and 20,000 | Savings 18,000 (36%) |
| 2 | Edit and delete | change an expense, unknown ID 99 | Updated; ID 99 rejected |
| 3 | Category rules | duplicate, blank, negative, in use | Rejected |
| 4 | Invalid amounts | 0, −5, `abc`, empty | Rejected |
| 5 | Savings limits | nothing spent; all spent | 100%; zero savings |
| 6 | Save and export | save twice, export CSV | One record; CSV written |
| 7 | Damaged file | broken JSON | Empty list, no crash |

### Travel Emergency Support
| # | Scenario | Inputs | Expected result |
|---|----------|--------|-----------------|
| 1 | Five preset scenarios | hotel 3,000; food 1,000 | Costs match the formulas |
| 2 | All cost parts | plus transport 2,000, other 1,500 | Extra 13,500 |
| 3 | Reserve too small | budget 60,000, 2 days | Shortage 17,200 |
| 4 | Partner deals | one verified, one not | Only the verified deal shown |
| 5 | Cheaper stay | cheaper hotel 2,000 | Saving 4,000 |
| 6 | Invalid values | negative or text | `ValueError` |

### Budget Stress Test
| # | Scenario | Inputs | Expected result |
|---|----------|--------|-----------------|
| 1 | Price rises | hotel 10%, food 50%, transport 20% | 2,400; 9,000; 1,200 |
| 2 | Exact budget | cost 42,000, extra 8,000, budget 50,000 | Remaining 0 |
| 3 | Combined scenarios | several together | Sum of all extras |
| 4 | Status labels | different budgets | Safe, At Risk, Over |
| 5 | Unknown scenario | `meteor` | `ValueError` |
| 6 | Reset | `reset()` | All zero |

### Shared Parts
| # | Scenario | Inputs | Expected result |
|---|----------|--------|-----------------|
| 1 | JSON storage | missing, damaged, overwritten files | Safe default; latest value kept |
| 2 | PDF reports | confirmed plan, monthly budget | PDF with details and footer on every page |
| 3 | Console menus | invalid choice, full trip and budget runs | Correct messages and totals |
| 4 | Web API | plan, confirm, simulate, save, PDF | Correct responses; bad input gives 400 |

---

**Author:** Hira Aslam · [github.com/its-hiraaslam](https://github.com/its-hiraaslam)
