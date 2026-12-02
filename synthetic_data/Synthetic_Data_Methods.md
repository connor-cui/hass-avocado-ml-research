# Synthetic-data notebooks

The two `.ipynb` files are the standalone generators. The remaining `.py`
files provide reusable interfaces that existing callers and tests import;
they are not unconverted copies of the notebooks. The notebooks contain
their own generation code and do not need those helper files to run.

| File | Role |
| --- | --- |
| `AugGuide_GaussianNoise_SyntheticData.ipynb` | Run this notebook for 10,000 Gaussian-perturbed rows. |
| `Gwanpua2018_HassEthylene_MonteCarlo.ipynb` | Run this notebook for 10,000 mechanistic-scenario rows. |
| `gwanpua2018_ode_parameter_sampling.py` | Imported sampling API retained for compatibility and regression checks. |
| `synthetic_data_io.py` | Shared validation, units, provenance and optional export functions for that API. |
| `notebook_workflow.py` | Compatibility helpers used to verify earlier exports. |
| `__init__.py` | Makes this folder importable as a Python package. |

Open either notebook in this folder and select **Run All**. Each contains its
own measurements, constants and generation code. The Monte Carlo notebook runs
from one code cell containing both setup and generation; the Gaussian notebook
has two code cells. Explanations introduce the calculations and interpret the plots. NumPy and Matplotlib are required; the ODE notebook
also uses SciPy. Neither notebook imports project modules or reads input files.

Both store 10,000 rows in `synthetic_data`, a numeric array with columns
`Time (days)`, `Ethylene (µL/kg/h)` and `Hue (degrees)`, in that order.
There are no automatic exports or long printed tables. Each rerun clears the
public result first; a failed generation leaves `synthetic_data` as `None`,
rather than exposing an earlier or partially generated table. The array stays available
in the running kernel:

```python
synthetic_data[:5]     # preview
synthetic_data[:, 1]   # every emission value
```

To inspect all rows later:

```python
with np.printoptions(threshold=np.inf):
    print(synthetic_data)
```

For integration, place the generation code before the model code that consumes
this array. A kernel restart clears memory; Run All recreates the same values
from the embedded inputs and seed.

## Gaussian measurement perturbations

`AugGuide_GaussianNoise_SyntheticData.ipynb` repeats the five supplied paired
25°C observations 2,000 times. Each emission and hue is independently multiplied
by `1 + noise`, with `noise` drawn from a zero-mean normal distribution whose
SD is `NOISE_FRACTION`. Days remain fixed. The default SD is 5% of
each original response; 2% and 10% comparison curves help explain this choice.
No measured error distribution is available for these paired observations.
Increasing the spread is a robustness experiment, not evidence of better training.
The compilation's uncertainty header cannot establish that spread: the linked
cherry-tomato [primary Figure 2](https://www.nature.com/articles/s41598-017-16851-y)
reports SE from three repeats. Numerical SDs require confirmed error values and
a justified conversion before they can set a measurement-noise model.

This is the tabular rule in Mehreen's augmentation guide, supplied PDF pp. 4–5;
its 2% SD is an example. Relative hue noise is a local, coordinate-dependent
robustness choice for this green-to-red series, not an angle-invariant color-error
model or an experimentally estimated uncertainty. Relative noise keeps zero emission at zero. Negative
emissions are clipped and hue wraps into 0–360 degrees, with correction counts
reported because these operations change the raw Gaussian distribution.
`source_row_ids` retains the source reading and `copy_ids` groups copied tables.
Copies of this shared source series must not cross training/test partitions.

The first figure shows original readings and perturbed responses through time.
The second compares raw percentage changes with the selected Gaussian density
and the two reference spreads. Each figure has setup and interpretation in prose.

## Mechanistic parameter scenarios

`Gwanpua2018_HassEthylene_MonteCarlo.ipynb` draws five parameters independently
within ±10% of the existing fitted tomato center and solves the five-state ODE.
The default 100 trajectories, each evaluated at 100 times, cover days 0–9 at 25°C.
`trajectory_ids`, `sampled_parameters`, `parameter_names`, `state_names` and `state_array` retain
the relationship between rows, parameters and internal states. The center curve,
full sampled range and measured points are compared
in a two-panel figure. The shaded range is a designed scenario envelope. The
final console line reports SUCCESS and the generated array size only after
simulation, checks and plotting finish. Failures raise an exception rather than
printing a successful completion message.

Gwanpua et al. (2018), Eqs. 1–4 and 8–11/Table 2, supplies the mechanism.
The independent joint parameter ranges adapt its Eq. 13 sensitivity scale;
they are not the paper's one-at-a-time calculation or a fitted uncertainty law.
The optional avocado mode keeps the separate eight-state reference with firmness
(Eqs. 5–7). Avocado mode uses constant 20°C air over days 0–8, holds its initial gas
concentration fixed, and samples softening activation rather than initial ripening
fraction. This is a reference scenario, not a recreation of the paper's measured
treatment-gas histories. Both modes preserve enzyme pools totaling 100 on the reference
percentage scale. Efflux is converted from nmol/kg/s to µL/kg/h at explicitly
specified temperature and pressure. The precise reporting gas constant differs
slightly from the rounded constant retained in the protected equations.

## How the other sources apply

Wendering & Nikoloski (2026), Boxes 2–3, provides the sampling/simulation context;
this notebook stops at ODE simulation. A surrogate would learn those outputs,
whereas a PINN would also penalize violations of the governing derivatives.
Neither network is needed to generate the present curves. The review's REKINDLE
and RENAISSANCE methods need constrained metabolic information absent here.
Li & Wang (2025), Sections 3.1–3.2, requires enzyme sequences and reaction
structures for molecular Km prediction; five fruit measurements cannot supply
those inputs. Pleiss (2024), Section 2.1, supports the explicit units, conditions
and provenance, rather than supplying another augmentation algorithm.

Verified local papers remain under `papers/`. The newer experimental workbooks
contain different conditions and provisional readings without matching hue for
this paired series, so the original five pairs remain embedded unchanged.
The baseline model, detector, experimental files and existing exports are preserved.
The reusable `.py` modules retain earlier API/export interfaces for existing
callers and tests; the current notebooks do not depend on them. No duplicate
standalone generator scripts are needed.
