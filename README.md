<p align="center">
  <img src="application/assets/icon.svg" alt="BikeShare Demand AI icon" width="84">
</p>

# BikeShare Demand AI

**Understand hourly bike demand with a transparent model built from scratch.**

![Python 3.13.15](https://img.shields.io/badge/Python-3.13.15-3776AB?logo=python&logoColor=white)
![NumPy 2.5.5](https://img.shields.io/badge/NumPy-2.5.5-013243?logo=numpy&logoColor=white)
![Streamlit 1.68.0](https://img.shields.io/badge/Streamlit-1.68.0-FF4B4B?logo=streamlit&logoColor=white)
![Manim Community 0.22.1](https://img.shields.io/badge/Manim_Community-0.22.1-008080)

Academic project by a team of **four students**. Predict the number of hourly
bike rentals from weather, time and calendar conditions, explain the mathematics,
and explore the results through an interactive local application.

The primary model is **multiple linear regression implemented with NumPy**:
predictions, MSE, gradients and parameter updates are written manually. Scikit-learn
is used for preprocessing, metrics and an independent comparison model.

**Start with the [executed academic notebook](notebooks/BikeShare_Demand_AI.ipynb)**:
eight parts, 45 cells, including 21 executed code cells. Explanations and academic
documentation are in French; the application and this overview are in English.

## Project status

- Scientific, technical and documentation audit: **PASS**; **258 tests passed**
  in the latest completed academic audit, with no broken pip requirements.
- Overall academic audit: **PARTIAL**, because exhaustive visual/keyboard checks
  and the origin of Chrome-profile asynchronous messaging errors remain open.
  The eight desktop pages and their first mobile views were inspected; authentic
  selected screenshots are included. No app exception was observed in AppTest.
- Data, preprocessing states, models, scientific results and five videos are saved.
- Final Canva presentation, ten-minute recording/edit and delivery archive remain future work.

See the [final audit](reports/final_technical_audit.md),
[UI/UX audit](reports/ui_ux_audit.md) and [publication report](reports/github_publication.md).
No CI or cloud deployment status is implied by the technology badges.

## Features and real screenshots

![Streamlit overview — authentic application capture](presentation/assets/ui_overview.jpg)

| Page | Features |
|---|---|
| Overview | Project, frozen metrics and chronological split |
| Data Explorer | Training-data filters, global reset, pagination, dictionary search and CSV export |
| Data Analytics | Demand, time, weather and relationships; charts built for the selected section |
| Demand Prediction | Seven inputs, presets, validation and stale-result invalidation |
| Scenario Comparison | Two scenarios, six presets, copy/swap, one-variable comparison and CSV |
| 24h Forecast | Conditional Simple/Advanced daily profiles, 24-hour batch, KPI and CSV |
| Model Performance | Archived train/validation/test comparisons, convergence and residuals |
| How It Works | Interactive pipeline, equations, synthetic gradient simulator and four local Manim videos |

<details>
<summary>Scenario comparison and conditional 24-hour forecast</summary>

![Two real scenarios](presentation/assets/ui_scenarios.jpg)
![Conditional daily profile](presentation/assets/ui_forecast.jpg)

</details>

Scenario differences are **not causal effects**. A daily profile is a conditional
estimate under supplied assumptions, without an external weather API or an
operational guarantee. Invalid hourly inputs block the entire daily total.
If the reference scenario is zero, relative change is undefined.

## Dataset and attribution

[UCI Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset),
Hadi Fanaee-T (2013), DOI [10.24432/C5W894](https://doi.org/10.24432/C5W894),
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Associated paper: Hadi Fanaee-T and João Gama,
[Event labeling combining ensemble detectors and background knowledge](https://doi.org/10.1007/s13748-013-0040-3).

The included `hour.csv` contains **17,379 rows × 17 columns**, Washington D.C.,
2011–2012. `day.csv` is supplementary. The CSV row count takes precedence over
the divergent 17,389-instance statement on the UCI page. Original source bytes,
the official archive and metadata are preserved; attribution and transformations
are documented in [dataset.md](docs/dataset.md).

Canonical source inputs: `season, hr, workingday, weathersit, temp, hum, windspeed`.
Target: `cnt`. **`casual` and `registered` are excluded** because their sum is the
target. Dates and identifiers are not silently included as features. Temperature
and wind remain normalized; model humidity is in [0,1], while the UI uses percent.
See the [dictionary](docs/data_dictionary.md), [conventions](docs/data_conventions.md)
and [prediction contract](docs/prediction_contract.md).

## Machine learning pipeline

![Scientific pipeline](docs/figures/pipeline.svg)

Whole-date chronological partitions, with no shuffling:

| Partition | Dates | Rows |
|---|---|---:|
| Train | 2011-01-01 → 2012-05-26 | 12,163 |
| Validation | 2012-05-27 → 2012-09-12 | 2,616 |
| Test | 2012-09-13 → 2012-12-31 | 2,600 |

Preprocessing is fitted **only on train**. V1 has **11 transformed features /
12 parameters**. V2 has **56 features / 57 parameters**, with hourly indicators
and hour × workingday interactions. The intercept is separate from X; V2 remains
linear in its coefficients. The same saved preprocessing serves training and inference.

V2 was selected **before opening the test set**, using raw validation MAE:
98.8247541082 versus 142.7444996359 for V1. No train+validation refit was performed.

### Mathematics from scratch

For $m$ observations, residuals $e=Xw+b-y$:

$$\hat y=Xw+b,\qquad J(w,b)=\frac{1}{m}\sum_{i=1}^{m}(\hat y_i-y_i)^2$$

$$\nabla_wJ=\frac{2}{m}X^Te,\qquad \frac{\partial J}{\partial b}=\frac{2}{m}\sum_i e_i$$

$$w\leftarrow w-\alpha\nabla_wJ,\qquad b\leftarrow b-\alpha\frac{\partial J}{\partial b}$$

Both parameters are updated simultaneously. There is no 1/2 factor in MSE.
Convergence is checked using the gradient norm; reaching the iteration budget
alone does not prove convergence. See [derivations and API](docs/linear_regression_math.md)
and [the actual implementation](src/linear_regression.py).

### Archived test results

| Model / output | MAE | RMSE | R² |
|---|---:|---:|---:|
| Mean Baseline · raw | 168.3212744515 | 227.0000246452 | -0.1224100589 |
| V1 · raw | 131.5238452878 | 197.2286244862 | 0.1526952654 |
| V2 · raw | 101.1240595465 | 139.8555538699 | 0.5739513667 |
| V2 · max(0, raw) | 98.5638192410 | 139.2983560360 | 0.5773394406 |

**Raw V2 MAE reduction versus Mean Baseline: 39.9219974564%.**
MAE/RMSE are rentals per hour. **R² is not the percentage of correct predictions.**
Values above are rounded for readability from [evaluation_summary.json](reports/evaluation_summary.json);
the JSON contains the exact values. No new training or test-selection campaign
was run for publication. The 282 negative raw V2 predictions are documented.
Application output is `max(0, raw)`; metrics, scenario differences and daily sums
use continuous values before display rounding.

[Saved training](reports/training_summary.json) ·
[Detailed evaluation](reports/model_evaluation.md) ·
[sklearn comparison](reports/figures/model_evaluation/11_sklearn_comparison.png)

## Stack and architecture

Python **3.13.15**, NumPy, pandas, Matplotlib/Seaborn, scikit-learn, JupyterLab,
Streamlit/Plotly, Manim Community/Cairo, PyAV and pytest. **12 direct dependencies,
146 application packages** are pinned; MiKTeX is an external prerequisite.

![Shared inference architecture](docs/figures/inference.svg)

```text
BikeShare/
├── application/           # Eight pages, components, services and local assets
├── config/                # Feature contract and chronological boundaries
├── data/raw/              # Official UCI sources, archive, provenance and hashes
├── data/processed/        # V1/V2 matrices, targets, row context and manifest
├── models/preprocessors/  # Train-fitted JSON states
├── models/trained/        # Models, selection, registry and evaluation receipt
├── notebooks/             # Executed academic notebook + five earlier notebooks
├── src/                   # NumPy algorithm, preprocessing, metrics and protocol
├── scripts/               # Reproduction and validation entry points
├── tests/                 # Scientific, environment and integration tests
├── manim/scenes/          # Four final animation sources
├── video/animations/      # Four final clips and the 110-second compilation
├── presentation/          # Bilingual narration and 16 indexed presentation assets
├── reports/               # Results, audits, figures and selected real screenshots
├── docs/                  # Architecture, user guide and reproducibility
├── .streamlit/config.toml # Local theme and loopback binding
├── requirements*.txt      # Exact versions
├── manim.cfg
└── AGENTS.md
```

[Five architecture diagrams](docs/architecture.md) cover preprocessing, gradient
descent, pipeline, inference and Streamlit. Business logic is separate from UI.
Artefacts are hash-verified before use; caches and results are invalidated by
relevant input/artifact changes. See the [user guide](docs/user_guide.md).

## Installation

The validated platform is **Windows x64 / Python 3.13.15**. Do not recreate an
existing environment. For a **fresh clone**, use your own compatible Python:

```powershell
git clone https://github.com/Yassine-Al/BikeShare.git
cd BikeShare
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --no-binary=srt --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name bikeshare-demand --display-name "Python 3.13 - BikeShare Demand"
```

If `py` is unavailable, invoke your installed Python explicitly. `requirements.txt`
lists direct dependencies; `requirements-lock.txt` includes the pinned transitive
dependencies. The lock is a Windows/Python snapshot, **not a universal lock**.
Another computer's complete installation has not been validated.

Install MiKTeX manually for Manim/LaTeX tests; enable the required `standalone`,
`preview`, Babel English and AMS packages. No global changes are performed by
the project. See [quickstart](docs/quickstart.md),
[reproducibility](docs/reproducibility.md) and [Manim setup](docs/manim_setup.md).
Do not copy `.venv`; the original machine's venv depends on its Python source installation.

### Launch Streamlit

```powershell
.\.venv\Scripts\python.exe -m streamlit run application/app.py --server.address=127.0.0.1
```

Open the local URL displayed by Streamlit; stop with Ctrl+C. No cloud deployment
or public server is configured.

### Open or execute notebooks

```powershell
.\.venv\Scripts\python.exe -m jupyterlab --ip=127.0.0.1 --no-browser
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bikeshare-demand --KernelManager.ip=127.0.0.1 --ExecutePreprocessor.timeout=180 notebooks/BikeShare_Demand_AI.ipynb
```

Choose **Python 3.13 - BikeShare Demand**. The academic notebook reuses saved
results and fits only a 21-point synthetic example. Earlier notebooks are retained.

### Tests and integrity validation

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py
.\.venv\Scripts\python.exe scripts/audit_scientific_consistency.py
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

All tests require the included executed academic notebook and final videos.
LaTeX tests require `latex` and `dvisvgm` in the process PATH. For an older terminal
that has not inherited the user's MiKTeX path, verify the directory and update
**only the current process** as described in [reproducibility](docs/reproducibility.md).

### Reproduce training deliberately

`run_preprocessing.py`, `train_models.py` and `evaluate_models.py` are available
for a **new, separate experiment directory**. They are not automatic audit steps.
Do not overwrite a locked experiment. Follow the [reproduction instructions and
protections](docs/reproducibility.md#reproduire-volontairement-lentraînement--distinct-de-laudit).
Publication does not retrain models or change their selection.

## Manim mathematical animations

Four silent H.264 clips, **1920×1080 at 30 FPS**: regression 20 s, MSE 25 s,
gradient descent 35 s and real convergence 30 s. Their included compilation is
**110 seconds**, assembled without re-encoding. Sources: `manim/scenes/`;
final media: [video/animations/](video/animations/).

```powershell
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg --renderer=cairo -r 1920,1080 --fps 30 manim/scenes/linear_regression.py LinearRegressionScene
```

This single command uses the configured media directory. Follow the
[complete commands](docs/reproducibility.md#reproduire-les-quatre-animations)
for the four final filenames. Preview at low resolution in an isolated directory
first. The existing Full HD clips are preserved during audit/publication.
[Bilingual narration](presentation/manim_narration.md) ·
[Video validation](reports/manim_validation.md).

## Limitations and future work

- Washington D.C. history from 2011–2012; transfer to another city/period is unproven.
- Frequent underestimation, especially peaks; no validated prediction intervals.
- Three weather-category-4 observations and none in test; extrapolation warnings apply.
- 165 missing hourly slots, left unfilled; timezone not specified by the source.
- Season/normalization ambiguities; no unsupported physical conversion.
- Observed rentals are not unmet demand; associations and scenarios are not causal.
- Visual/accessibility review remains partial; see [remaining checks](docs/user_guide.md#validation-visuelle).

Future work includes completing the visual checks, studying model limitations
under a separately authorized protocol, and preparing the final presentation.
The [16 indexed resources](presentation/assets_index.md) include the logo/icon,
six scientific figures, two diagrams and six authentic desktop captures.
An indicative ten-minute presentation allocates 150 seconds per student,
including the 110 seconds of animations; this is not a finished recording.

## Authors and licensing

Available author: **Yassine**, GitHub [@Yassine-Al](https://github.com/Yassine-Al).
The project has four students; the other names, programs and institution remain
to be completed in the notebook and [team section](docs/user_guide.md#groupe-et-future-vidéo-de-dix-minutes).

The **dataset** is attributed above under **CC BY 4.0**. This attribution does
not grant a software license to the rest of the repository. No software license
has been selected or added on behalf of the team.
