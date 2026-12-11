# LifePilot: AI-Powered Student Life Management Assistant

Artificial Intelligence course CCA project, Air University (Kamra), BSCS-F24B.
Group: Faiqa Umar (245161), Anisa Khan (245215). Instructor: Mustajab Hussain.

LifePilot reads a task typed in everyday language, extracts the due date and hours,
suggests type, effort and priority, and builds a 7-day study plan around the student's free hours.

- **Search:** A* builds the plan; UCS and GBFS are compared (scheduler.py, planner.py).
- **Machine learning:** Logistic Regression, KNN, Linear Regression, Decision Tree, ANN (scikit-learn).
- **Data:** task dataset (samder03/Project1, MIT) and Open University Learning Analytics Dataset (CC BY 4.0).
- **Report:** docs/LifePilot_Report.pdf

## Run

    pip install -r requirements.txt
    streamlit run app.py

## Reproduce results

    python test_scheduler.py   # A* and UCS against brute force
    python test_app.py         # parser and app checks
    python models.py           # effort and priority  -> results/metrics.txt
    python risk.py             # late-risk            -> results/risk_metrics.txt
    python tasktype.py         # task type            -> results/tasktype_metrics.txt
    python benchmark.py        # search comparison    -> results/search_benchmark.txt
    python risk_features.py     # late-risk features   -> results/risk_feature_check.txt
    python prepare_oulad.py    # only to rebuild data/late_risk.csv.gz from OULAD files in raw/

## Screenshots
![Main](docs/screenshots/ui_main.jpg)
![AI Lab](docs/screenshots/ui_lab.jpg)

## Limitations
Effort and priority models are modest (small dataset); the task-type model is trained on synthetic
sentences; the late-risk model has low precision and does not affect the plan; the plan covers 7 days.
See the report for details.

## Data and credits
Task data: S. Der and S. Chopra, samder03/Project1 (MIT). OULAD: Kuzilek, Hlosta, Zdrahal,
doi:10.24432/C5KK69 (CC BY 4.0). An AI assistant (Claude) helped with code, sentences and report drafting.
