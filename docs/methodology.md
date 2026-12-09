# Methodology & Governing Equations

## 1. Water Depth Envelope

For each 2D computational cell $i$ across timesteps $t \in \{1, \dots, T\}$:

$$
D_i(t) = \max\bigl(0,\; \text{WSE}_i(t) - z_{\min, i}\bigr), \qquad D_{\max, i} = \max_{t} D_i(t)
$$

## 2. Stage–Discharge Rating Curve Calibration

HydroRAS-Kit fits the hydraulic power law using bounded nonlinear least squares (`scipy.optimize.curve_fit`):

$$
Q(H) = a\,(H - H_0)^b
$$

Goodness of fit is evaluated via $R^2$, Nash–Sutcliffe Efficiency (NSE), and RMSE:

$$
\text{NSE} = 1 - \frac{\sum (Q_{\text{obs}} - Q_{\text{pred}})^2}{\sum (Q_{\text{obs}} - \bar{Q}_{\text{obs}})^2}, \qquad \text{RMSE} = \sqrt{\frac{1}{N}\sum (Q_{\text{obs}} - Q_{\text{pred}})^2}
$$

## 3. Depth × Velocity Flood Hazard Classes (ARR / USBR)

| Class | Risk Level | Hydraulic Criterion |
| :--- | :--- | :--- |
| **Dry** | Non-Inundated | $D < 0.01\text{ m}$ |
| **H1** | Low Hazard | $D \cdot V \le 0.3\text{ m}^2/\text{s}$ and $D \le 0.3\text{ m}$ |
| **H2** | Moderate Hazard | $D \cdot V \le 0.6\text{ m}^2/\text{s}$ and $D \le 0.5\text{ m}$ |
| **H3** | Significant Hazard | $D \cdot V \le 1.2\text{ m}^2/\text{s}$ and $D \le 1.2\text{ m}$ |
| **H4** | Extreme Hazard | $D \cdot V > 1.2\text{ m}^2/\text{s}$ or $D > 1.2\text{ m}$ |
