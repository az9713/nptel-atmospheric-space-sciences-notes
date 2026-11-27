# Interactive laboratories

These three models expose a parameter dependence derived in the chapters. Their outputs are idealized calculations, not observational data or forecasts. All controls work offline. Standalone Python labs are linked at the end of each chapter and run with Python 3.11 or newer without third-party libraries.

## Warm columns are thicker

For constant gravity and layer-mean virtual temperature, the 1000–500 hPa thickness is $\Delta Z=(R_d\overline{T_v}/g)\ln2$. Move the temperature and compare with [Chapter 4](ch04.html).

<div class="lab-panel" data-lab="column"><label for="column-temperature">Mean virtual temperature, K</label><input id="column-temperature" type="range" min="220" max="320" value="280" step="1"><output class="lab-result" for="column-temperature" aria-live="polite">Enable JavaScript for the interactive calculation.</output></div>

## Oblique sunlight raises a Chapman production peak

In the plane-parallel, monochromatic model, a solar zenith angle $\chi$ shifts the production maximum upward by $-\ln\cos\chi$ scale heights. Its peak production is reduced by a factor $\cos\chi$. This is production, not electron density. See [Chapter 13](ch13.html). The plot uses production relative to the overhead-Sun maximum, with dimensionless height from −2 to 6.

<div class="lab-panel" data-lab="chapman"><label for="solar-angle">Solar zenith angle, degrees</label><input id="solar-angle" type="range" min="0" max="80" value="45" step="1"><output class="lab-result" for="solar-angle" aria-live="polite">Enable JavaScript for the interactive calculation.</output><svg class="plot" viewBox="0 0 440 240" role="img" aria-label="Chapman production profile: dimensionless height versus normalized production"><line x1="35" y1="15" x2="35" y2="215" stroke="#819cb1"/><line x1="35" y1="215" x2="405" y2="215" stroke="#819cb1"/><polyline fill="none" stroke="#f4cd99" stroke-width="3"/><text x="40" y="233" fill="#e3e9ee" font-size="12">Production / overhead-Sun peak: 0 to 1</text><text x="40" y="15" fill="#e3e9ee" font-size="12">Height / scale height: −2 to 6, increasing upward</text></svg></div>

## Stronger mirrors narrow the loss cone

Let $\mathcal R=B_m/B_0$ be the mirror ratio. The equatorial loss-cone half-angle satisfies $\sin^2\alpha_L=1/\mathcal R$. For an isotropic population and two symmetric loss cones, the angular fraction is $1-\cos\alpha_L$. This is a geometrical population fraction, not a precipitation rate; see [Chapter 17](ch17.html).

<div class="lab-panel" data-lab="mirror"><label for="mirror-ratio">Mirror ratio</label><input id="mirror-ratio" type="range" min="1" max="20" value="4" step="0.1"><output class="lab-result" for="mirror-ratio" aria-live="polite">Enable JavaScript for the interactive calculation.</output></div>
