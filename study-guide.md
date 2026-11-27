# Study guide

Use the course as three connected models. The neutral atmosphere is a moving, compressible, reactive gas. Clouds add phase change and particle-size distributions. The upper atmosphere adds charge, collective electric response, and particle orbits.

## Suggested sequence

Read Chapters 1–4 for forcing, structure, momentum, and vertical support. Chapters 5–9 build parcel thermodynamics and stability. Chapters 10–11 explain why a visible cloud need not rain. Chapters 12–14 construct the ionized medium. Chapters 15–18 connect particle motion to trapping, precipitation, and light.

For each chapter, derive its main equation without looking at the page, calculate the numerical example, run the laboratory, and solve the exercises before opening their solutions. A successful numerical run does not replace checking the model's assumptions.

## Shared notation and constants

| Symbol | Meaning and units |
|---|---|
| $T,T_v,\theta$ | Absolute, virtual, and potential temperature, K |
| $p,e,e_s$ | Total, vapor, and saturation vapor pressure, Pa |
| $\rho,z,Z,\Phi$ | Density, kg m$^{-3}$; geometric and geopotential height, m; geopotential, m$^2$ s$^{-2}$ |
| $r,q_v$ | Water-vapor mass per dry-air mass and per total gas mass, kg kg$^{-1}$ |
| $\Gamma=-dT/dz$ | Positive temperature-decrease rate, K m$^{-1}$ |
| $S,s$ | Saturation ratio and supersaturation $s=S-1$ |
| $a,D$ | Droplet radius and diameter, m unless explicitly converted |
| $Q,m,n_e$ | Particle charge, C; mass, kg; electron density, m$^{-3}$ |
| $\mathbf E,\mathbf B$ | Electric field, V m$^{-1}$; magnetic induction, T |
| $\omega_c,\mu$ | Signed gyrofrequency $QB/m$, s$^{-1}$; magnetic moment $mv_\perp^2/(2B)$, J T$^{-1}$ |

Rounded teaching values are $R_d=287$, $R_v=461.5$, and $c_{pd}=1004$ in J kg$^{-1}$ K$^{-1}$; $g=9.81$ m s$^{-2}$. Each chapter defines its own additional constants and assumptions. Humidity $q_v$ is never particle charge $Q$.

## Connections worth pursuing

The same exponential profile appears in hydrostatic pressure and Boltzmann particle populations, but the potential and equilibrium assumptions differ. The same stability calculation appears in parcel oscillations and plasma perturbations, but the restoring forces differ. Köhler activation and magnetic loss cones both define thresholds, yet their phase-space variables and dissipation mechanisms are different.

A useful solo project is to build a **dimension-aware model notebook** that refuses to extrapolate when its regime checks fail. Combine a sounding-derived parcel calculation with a Chapman layer and a guiding-center simulator. Report each model's residuals and ordering parameters alongside its plotted predictions. This turns the course into a study of when reduced models are trustworthy.
