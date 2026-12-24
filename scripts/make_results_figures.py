#!/usr/bin/env python3
"""Data figures of the paper. Run from the repository root: python scripts/make_results_figures.py
Reads data/*.json and data/motif_ranking_*.txt; writes figures/fig_4_adherence.pdf and figures/fig_6_motif_zipf.pdf."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BLUE, ORANGE, INK, MUTED, GRID = '#2a78d6', '#eb6834', '#333333', '#666666', '#e3e3e3'
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Liberation Sans', 'Arial', 'DejaVu Sans'],
                     'font.size': 8, 'axes.labelsize': 8, 'axes.titlesize': 8.5, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5,
                     'axes.edgecolor': '#999999', 'axes.linewidth': 0.6, 'xtick.color': INK, 'ytick.color': INK, 'text.color': INK,
                     'axes.labelcolor': INK, 'pdf.fonttype': 42, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6})


def series(ax, rows, color, dashed=False, label=None, dx=0.0, marker='o'):
    x = [i + dx for i in range(len(rows))]
    y, lo, hi = zip(*rows)
    ax.plot(x, y, color=color, lw=1.6, ls=(0, (4, 2.4)) if dashed else '-', zorder=3, label=label, marker=marker, ms=4.8,
            mec='white', mew=0.8, solid_capstyle='round')
    ax.vlines(x, lo, hi, color=color, lw=0.9, zorder=2, alpha=0.75)


def frame(ax, ticks, xlabel, title):
    ax.set_xticks(range(len(ticks)), ticks)
    ax.set_xlim(-0.35, len(ticks) - 0.65)
    ax.set_ylim(-3, 104)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.grid(axis='y', color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_xlabel(xlabel)
    ax.set_title(title, loc='left', pad=5)


def adherence():
    L = json.load(open('data/hits_by_length.json'))
    F = json.load(open('data/hits_by_frequency.json'))
    fig, ax = plt.subplots(1, 3, figsize=(6.75, 2.2), sharey=True, gridspec_kw={'width_ratios': [1, 1.16, 1.16]})
    keys = ['4', '5-6', '7-8', '9-10']
    series(ax[0], [L['motigen_qwen'][k]['hit'] for k in keys], BLUE, dx=-0.04)
    series(ax[0], [L['notagen_same_data'][k]['hit'] for k in keys], ORANGE, marker='s', dx=0.04)
    series(ax[0], [L['motigen_qwen'][k]['chance'] for k in keys], MUTED, dashed=True, marker='D')
    frame(ax[0], ['4', '5–6', '7–8', '9–10'], 'Notes in the prompted motif', '(a) Melodic motif, by length')
    ax[0].set_ylabel('Pieces with the motif (%)')
    for a, key, title in ((ax[1], 'melodic', '(b) Melodic motif, by frequency'), (ax[2], 'rhythmic', '(c) Rhythmic motif, by frequency')):
        series(a, F[key]['model'], BLUE, dx=-0.04)
        series(a, F[key]['control'], MUTED, dashed=True, marker='D', dx=0.04)
        t = [b.replace('-', '–') for b in F[key]['bins']]
        t = [b.replace('1,000–2,999', '1k–3k').replace('3,000+', '3k+').replace('1,000–9,999', '1k–10k').replace('10,000+', '10k+') for b in t]
        frame(a, t, 'Training records with the motif', title)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=BLUE, lw=1.6, marker='o', ms=4.8, mec='white', mew=0.8), Line2D([], [], color=ORANGE, lw=1.6, marker='s', ms=4.8, mec='white', mew=0.8),
         Line2D([], [], color=MUTED, lw=1.6, ls=(0, (4, 2.4)), marker='D', ms=4.8, mec='white', mew=0.8)]
    fig.legend(h, ['MotiGen on Qwen', 'MotiGen on NotaGen-X', 'Chance'], loc='upper center', ncol=3, frameon=False, fontsize=8,
               bbox_to_anchor=(0.53, 1.02), handlelength=2.6, columnspacing=2.2)
    fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=1.3)
    fig.savefig('figures/fig_4_adherence.pdf', metadata={'Creator': None, 'Producer': None, 'CreationDate': None})


def zipf():
    rank = lambda f: [int(l.split(None, 1)[0]) for l in open(f)]
    full, cond = rank('data/motif_ranking_full.txt'), rank('data/motif_ranking_conditioning.txt')
    fig, ax = plt.subplots(figsize=(4.4, 2.75))
    for lo, hi, lab in ((1, 10, 'A: head\n(1–10)'), (11, 40, 'B: mid\n(11–40)'), (41, 210, 'C: tail\n(41–210)')):
        ax.axvspan(lo * 0.955 if lo > 1 else 0.88, hi * 1.045, color='#f1f3f6' if lab[0] != 'B' else '#e4e8ee', lw=0, zorder=0)
        ax.text((lo * hi) ** 0.5, 0.00075, lab, ha='center', va='bottom', color=MUTED, fontsize=7.5, linespacing=1.15)
    for c, col in ((full, BLUE), (cond, ORANGE)):
        n = sum(c)
        ax.plot(range(1, len(c) + 1), [100 * v / n for v in c], color=col, lw=1.5, marker='o', ms=2.4, mew=0, zorder=3)
    ax.annotate('Single-voice pool:\n217,146 pieces, 210 patterns', (3, 100 * full[2] / sum(full)), xytext=(1.12, 0.55), fontsize=7.5,
                arrowprops=dict(arrowstyle='-', color=BLUE, lw=0.8, shrinkB=3), va='center')
    ax.annotate('Conditioning set:\n20,714 pieces, 186 patterns', (11, 100 * cond[10] / sum(cond)), xytext=(13.5, 9.5), fontsize=7.5,
                arrowprops=dict(arrowstyle='-', color=ORANGE, lw=0.8, shrinkB=3), va='center')
    ax.set_xscale('log'); ax.set_yscale('log')
    ax.set_xlim(0.88, 235); ax.set_ylim(0.0003, 60)
    ax.set_xticks([1, 10, 100], ['1', '10', '100'])
    ax.set_yticks([10, 1, 0.1, 0.01, 0.001], ['10', '1', '0.1', '0.01', '0.001'])
    ax.minorticks_off()
    ax.set_xlabel('Motif rank'); ax.set_ylabel('Pieces with the label (%)')
    ax.grid(axis='y', color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig('figures/fig_6_motif_zipf.pdf', metadata={'Creator': None, 'Producer': None, 'CreationDate': None})
    print('top-2 share: full %.1f, conditioning %.1f' % (100 * sum(full[:2]) / sum(full), 100 * sum(cond[:2]) / sum(cond)))


adherence()
zipf()
