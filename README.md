# Artemis II Cubic Splines

*Parameterized Cubic Spline Mission Simulator*

An interactive 3D/2D trajectory simulator built in **Python** and **Streamlit** for a free-return trajectory inspired by the **Artemis II** mission. Implemented from scratch using **Parameterized Natural Cubic Splines**, **Gaussian Elimination with Partial Pivoting**, and **exact analytical differentiation**.

> **Modeling note:** This system models a smooth kinematic ($C^2$) approximation between key mission waypoints (scale: `1 unit = 1,000 km`, duration: `10 days`), not a gravitational N-body orbital integrator.

---

## Purpose & Who It Helps

Representing a round-trip lunar trajectory as a standard function $y = f(x)$ is mathematically impossible because the spacecraft turns back toward Earth, producing multiple $y$ values for the same $x$. This project solves that problem by parameterizing each axis over time $t$ and provides practical value for:

- **Numerical methods students & instructors**: Connects three core numerical topics (piecewise cubic interpolation, linear system solving, and analytical differentiation) in a visual, interactive case study without relying on black-box interpolation libraries.
- **Kinematic trajectory analysis**: Lets users adjust orbital inclination ($Z$), crossover point ($X$), and elapsed mission days in real time while inspecting the tridiagonal matrix $A$, right-hand vectors $B$, moments $M$, and exporting telemetry to CSV.
- **Local reliability & verifiability**: Runs completely offline with automated unit tests verifying $C^0, C^1, C^2$ continuity, analytical derivatives, and safe lunar flyby clearances.

---

## Tech Stack

- **Language**: Python 3.12+
- **Numerical Computing**: NumPy (`>=1.24`)
- **Data & Export**: Pandas (`>=2.0`)
- **3D / 2D Visualization**: Plotly (`>=5.18`), Matplotlib (`>=3.7` in notebook)
- **Web UI**: Streamlit (`>=1.32`)
- **Testing**: `unittest` (Python standard library)

---

## Repository Structure

```text
artemis-ii-cubic-splines/
├── docs/
│   ├── screenshots/
│   │   ├── 01_deep_space_3d.png
│   │   ├── 02_lunar_perilune_3d.png
│   │   ├── 03_splashdown_complete_3d.png
│   │   ├── 04_telemetry_metrics.png
│   │   ├── 05_coordinates_csv.png
│   │   └── 06_math_engine_inspector.png
│   └── video/
│       └── demo_artemis_ii.mp4
├── notebooks/
│   └── Splines.ipynb     # Academic notebook with mathematical theory, exercises, and kinematic plots
├── tests/
│   └── test_splines.py   # Unit tests (C0/C1/C2 continuity, analytical derivatives, lunar clearance)
├── .gitignore            # Git ignore rules
├── app_artemis.py        # Streamlit web interface, caching, navigation alerts, and CSV export
├── graficos.py           # WebGL 3D viewer (procedural Earth/Moon) and 2D orthogonal projections
├── mision_artemis.py     # Real-scale Artemis II parameterization and physical telemetry calculations
├── README.md             # Project documentation
├── requirements.txt      # Python dependencies
└── splines_math.py       # Pure numerical engine: tridiagonal matrix, Gauss solver, coefficients, derivatives
```

---

## Mathematical Model & Implementation

| Component | Where | Role |
| :--- | :--- | :--- |
| **Time Parameterization** | `mision_artemis.py` | Decouples $x(t), y(t), z(t)$ over $t \in [0, 10]$ days to handle multi-valued return loops cleanly. |
| **Tridiagonal System ($AM=B$)** | `splines_math.py` | Builds matrix $A$ (zero-initialized via `np.zeros`) and a single reusable `construir_vector_B` helper for all 3 axes. |
| **Gaussian Elimination** | `splines_math.py` | Solves $AM = B$ with partial pivoting and back substitution without mutating input arrays. |
| **Natural Cubic Spline** | `splines_math.py` | Enforces $M_0 = M_n = 0$ and computes $(a_i, b_i, c_i, d_i)$ ensuring $C^0, C^1, C^2$ continuity. |
| **Analytical Kinematics** | `splines_math.py` / `mision_artemis.py` | Computes exact velocity $S'(t)$ and acceleration $S''(t)$ directly from spline coefficients (avoiding boundary finite-difference error). |
| **WebGL Visualization** | `graficos.py` | Renders Earth ($R=6{,}371\text{ km}$) and Moon ($R=1{,}737\text{ km}$) at real scale alongside the projected trajectory. |

---

## System Flow

1. **Configuration (`app_artemis.py`)**: The user adjusts orbital inclination ($Z$), crossover point ($X$), and elapsed mission days ($t \in [0, 10]$) from the sidebar.
2. **Spline Solving (`mision_artemis.py` + `splines_math.py`)**: Solves the independent linear systems for each axis and evaluates position, velocity, and acceleration across `1,001` time steps ($0.01\text{ days/step}$), cached with `@st.cache_data`.
3. **Telemetry & Alerts**: Computes relative speed ($\text{km/h}$), $\Delta v$, acceleration ($\text{km/h}^2$), apparent $G$-force, cumulative odometer ($\text{km}$), and navigation status alerts (deep space, perilune, lunar impact, or splashdown).
4. **Visualization & Export (`graficos.py`)**: Renders the 3D scene with traveled and projected paths, 2D projections ($X\text{-}Y$ and $X\text{-}Z$), a downloadable `.csv` coordinate table, and an expandable inspector for $A, B_x, B_y, B_z$, and $M$.

---

## How to Run

### Interactive Application (Streamlit)
```bash
pip install -r requirements.txt
streamlit run app_artemis.py
```

### Academic Notebook
Open `notebooks/Splines.ipynb` in Jupyter / VS Code and run the cells sequentially using the same Python environment.

### Running Unit Tests
```bash
python -m unittest discover -s tests -v
```

---

## Screenshots & Demo

### 3D Trajectory & Mission Phases
| Deep Space Transit (Day 2.1) | Lunar Perilune Flyby (Day 5.0) |
| :---: | :---: |
| ![Deep Space Transit](docs/screenshots/01_deep_space_3d.png) | ![Lunar Perilune](docs/screenshots/02_lunar_perilune_3d.png) |

| Complete Free-Return Orbit (Day 10.0) | Real-Time Telemetry Metrics |
| :---: | :---: |
| ![Complete Orbit](docs/screenshots/03_splashdown_complete_3d.png) | ![Telemetry Metrics](docs/screenshots/04_telemetry_metrics.png) |

### Data Export & Mathematical Engine
| Coordinate Table & CSV Export | Internal Math Inspector ($AM = B$) |
| :---: | :---: |
| ![Coordinates & CSV](docs/screenshots/05_coordinates_csv.png) | ![Math Engine Inspector](docs/screenshots/06_math_engine_inspector.png) |

- **Full Demo Video**: [Watch Demo (`demo_artemis_ii.mp4`)](docs/video/demo_artemis_ii.mp4)

---

## Current Limitations & Future Work

### Current Limitations
- **Kinematic model vs. real orbital dynamics**: Splines smoothly interpolate spatial waypoints over time rather than solving gravitational equations (two/three-body problem or Kepler's laws). As a result, perilune speed is lower than mid-course speeds, unlike a physical gravity-assisted trajectory.
- **Natural boundary condition ($M_0 = M_n = 0$)**: Forces zero initial and final acceleration, which yields a non-zero initial velocity that shifts with the chosen crossover point.
- **Solver complexity ($O(n^3)$)**: Uses Gaussian Elimination with Partial Pivoting for classroom clarity, even though a strictly diagonally dominant tridiagonal matrix can be solved faster.
- **Static celestial bodies**: Earth and the Moon remain fixed in the reference frame without planetary rotation or lunar orbital motion over the 10-day window.

### Future Work
- **Thomas Algorithm (TDMA)**: Replace general Gaussian elimination with an $O(n)$ tridiagonal solver.
- **Clamped splines**: Allow specifying initial and final velocities ($S'(t_0), S'(t_n)$) matching Trans-Lunar Injection (TLI) and atmospheric reentry speeds.
- **Physics integrator comparison (RK4)**: Compare the spline-interpolated path against a numerically integrated Earth–Moon gravitational trajectory.
- **Dynamic waypoints & playback**: Support adding/editing waypoints from the UI and continuous mission playback animation.

---

## Authors & Context

Developed as the final project for the **Computational Methods** course (Faculty of Engineering, Universidad La Salle México):

- **Angel Santiago Quezada Tapia** ([@AngelQuez06](https://github.com/AngelQuez06))
- **Marlon Sebastian Molina Rodríguez** ([@Setzedich](https://github.com/Setzedich))
- **Luis Gabriel Buendía Cortés**

---

## Usage & Rights

**All Rights Reserved.** This repository is published for portfolio and reference purposes only. You may inspect it as a guide, but copying, redistributing, or submitting this code as your own work is not permitted without explicit permission.

