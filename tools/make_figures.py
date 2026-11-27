"""Reproduce original teaching figures from the chapter equations."""
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'figures'
plt.rcParams.update({
    'figure.facecolor': '#142334', 'axes.facecolor': '#142334',
    'text.color': '#e3e9ee', 'axes.labelcolor': '#e3e9ee',
    'xtick.color': '#afbdcc', 'ytick.color': '#afbdcc',
    'axes.edgecolor': '#819cb1', 'grid.color': '#3a5268',
    'font.family': 'DejaVu Sans', 'font.size': 13,
    'svg.hashsalt': 'atmospheric-space-study-edition',
})
COLORS = ['#9fd3e9', '#f4cd99', '#c1afdc', '#a5c9bb']


def save(stem, title, draw):
    figure, axis = plt.subplots(figsize=(10, 5.7), layout='constrained')
    draw(axis)
    axis.set_title(title, loc='left', pad=18, fontsize=17)
    axis.grid(alpha=0.6)
    legend = axis.legend(loc='best', frameon=True, fontsize=11)
    legend.get_frame().set_facecolor('#142334')
    legend.get_frame().set_edgecolor('#819cb1')
    for text in legend.get_texts():
        text.set_color('#e3e9ee')
    figure.savefig(OUT / f'{stem}.svg', metadata={'Date': None})
    svg = OUT / f'{stem}.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text(encoding='utf-8').splitlines())+'\n', encoding='utf-8', newline='\n')
    figure.savefig(OUT / f'{stem}.png', dpi=160, metadata={'Software': 'Study Edition'})
    plt.close(figure)


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    def column(axis):
        height = np.linspace(0, 12, 301)
        for temperature, color in zip((270, 290), COLORS):
            pressure = 1000 * np.exp(-9.81 * height * 1000 / (287 * temperature))
            axis.plot(pressure, height, label=f'{temperature} K isothermal', color=color, lw=2.5)
        axis.axvline(500, ls='--', lw=1.4, color='#afbdcc', label='500 hPa surface')
        axis.set(xlabel='Pressure (hPa)', ylabel='Geometric height (km), constant g')
    save('hydrostatic', 'A warmer column has greater pressure-surface thickness', column)

    def parcel(axis):
        height = np.linspace(0, 5, 501)
        dry = 9.81 / 1004 * 1000
        lcl = 10 / (dry - 1.8)
        parcel_temperature = np.where(height <= lcl, 300 - dry * height,
                                      300 - dry * lcl - 5 * (height - lcl))
        axis.plot(parcel_temperature, height, color=COLORS[1], lw=2.5, label='Lifted parcel')
        axis.plot(300 - 7 * height, height, color=COLORS[0], lw=2.5, label='Environment, 7 K/km')
        axis.plot(290 - 1.8 * height[height <= lcl], height[height <= lcl],
                  color=COLORS[2], ls=':', lw=2, label='Parcel dew point before saturation')
        axis.axhline(lcl, color='#afbdcc', ls='--', label=f'LCL, {lcl:.2f} km')
        axis.set(xlabel='Temperature (K)', ylabel='Height (km)')
    save('parcel', 'Saturation precedes recovery of positive buoyancy', parcel)

    def stability(axis):
        frequency = math.sqrt(9.81 / 280 * (9.81 / 1004 - 0.006))
        time = np.linspace(0, 20, 501)
        axis.plot(time, 100 * np.cos(frequency * time * 60), color=COLORS[0],
                  lw=2.5, label='100 m initial displacement, zero velocity')
        axis.axhline(0, color='#afbdcc', lw=1)
        axis.set(xlabel='Time (min)', ylabel='Displacement (m)')
    save('stability', 'A stable dry parcel oscillates rather than remaining still', stability)

    def kohler(axis):
        radius = np.linspace(0.55e-6, 8e-6, 700)
        a, b = 1.1e-9, 1e-21
        equilibrium = 100 * (a / radius - b / radius**3)
        critical = math.sqrt(3 * b / a)
        axis.plot(radius * 1e6, equilibrium, color=COLORS[1], lw=2.5,
                  label='Equilibrium supersaturation')
        axis.axhline(100 * 2*a / (3*critical), color=COLORS[0], ls='--',
                     label='Critical supersaturation, 0.0444%')
        axis.scatter([critical*1e6], [100*2*a/(3*critical)], color=COLORS[0], zorder=5)
        axis.set(xlabel='Wet droplet radius (micrometres)',
                 ylabel='Supersaturation (%)', ylim=(-0.05, 0.06))
    save('kohler', 'Curvature and solute create an activation maximum', kohler)

    def chapman(axis):
        height = np.linspace(-2, 6, 600)
        for degrees, color in zip((0, 45, 60, 80), COLORS):
            cosine = math.cos(math.radians(degrees))
            production = np.exp(1 - height - np.exp(-height) / cosine)
            axis.plot(production, height, color=color, lw=2.3,
                      label=f'Solar zenith angle {degrees} degrees')
        axis.set(xlabel='Production / overhead-Sun peak production',
                 ylabel='Height relative to overhead peak (scale heights)')
    save('chapman', 'Oblique sunlight raises and weakens the production maximum', chapman)

    def mirror(axis):
        angle = np.linspace(10, 90, 500)
        required = 1 / np.sin(np.radians(angle))**2
        axis.plot(angle, required, color=COLORS[0], lw=2.5,
                  label='Required turning field / central field')
        axis.axhline(4, color=COLORS[1], ls='--', label='Available mirror ratio = 4')
        axis.axvline(30, color=COLORS[2], ls=':', label='Loss-cone half-angle = 30 degrees')
        axis.axvspan(10, 30, color='#6b4d4b', alpha=0.35, label='Reaches the chosen end boundary')
        axis.set(xlabel='Central pitch angle (degrees)', ylabel='Field ratio', ylim=(1, 12))
    save('mirror', 'Small pitch angles require stronger fields to reflect', mirror)
    print('Created six original figures in SVG and PNG.')


if __name__ == '__main__':
    main()
