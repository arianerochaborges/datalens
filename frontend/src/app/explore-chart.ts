import { Component, ElementRef, effect, input, output, viewChild } from '@angular/core';
import type { Data, Layout, PlotMouseEvent } from 'plotly.js';
import type { Analysis } from './model';
import { words } from './i18n';

@Component({
  selector: 'dl-plot',
  template: '<div #canvas></div>',
  styles:
    ':host,div{display:block;min-width:0;height:260px;overflow:hidden}:host.box,:host.box div{height:130px}',
})
export class ExploreChart {
  data = input.required<Analysis>();
  kind = input.required<'hist' | 'box' | 'scatter' | 'month'>();
  en = input(false);
  dark = input(false);
  selected = output<number[]>();
  canvas = viewChild.required<ElementRef<HTMLDivElement>>('canvas');
  constructor() {
    effect((cleanup) => {
      const el = this.canvas().nativeElement,
        a = this.data(),
        kind = this.kind(),
        en = this.en(),
        dark = this.dark();
      const locale = en ? 'en-US' : 'pt-BR';
      const t = (k: string) => words[k][en ? 1 : 0];
      const fmt = (n: number) => n.toLocaleString(locale, { maximumSignificantDigits: 8 });
      const accent = dark ? '#aa96ff' : '#755bea',
        grid = dark ? '#39445a' : '#e6eaf1';
      const axis = {
        gridcolor: grid,
        zeroline: false,
        automargin: true,
        fixedrange: true,
        nticks: 6,
      };
      const layout: Partial<Layout> = {
        margin: { l: 42, r: 22, t: 12, b: 35 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        font: { family: 'Inter Variable', size: 11, color: dark ? '#cad4ed' : '#546078' },
        showlegend: false,
        xaxis: { ...axis, showgrid: false },
        yaxis: axis,
        separators: en ? '.,' : ',.',
      };
      let series: Data[] = [];
      let groups: number[][] = [];
      if (kind === 'hist') {
        groups = a.bins.map((b) => b.ids);
        const names = a.bins.map((b) =>
          b.low.toLocaleString(locale, { maximumSignificantDigits: 5 }),
        );
        const stride = Math.ceil(names.length / (el.clientWidth < 460 ? 4 : 7));
        layout.bargap = 0.08;
        layout.xaxis = {
          ...layout.xaxis,
          tickmode: 'array',
          tickvals: names.map((_, i) => i).filter((i) => i % stride === 0),
          ticktext: names.filter((_, i) => i % stride === 0),
          tickangle: -20,
        };
        series = [
          {
            type: 'bar',
            marker: { color: accent },
            x: names.map((_, i) => i),
            y: groups.map((g) => g.length),
            textposition: 'none',
            text: a.bins.map((b) => fmt(b.low) + ' – ' + fmt(b.high)),
            hovertemplate: '%{text}<br>' + t('rows') + ' · %{y}<extra></extra>',
          },
        ];
      } else if (kind === 'box') {
        const [l, h] = a.whiskers,
          q = a.stats['q1'],
          m = a.stats['median'],
          u = a.stats['q3'];
        layout.yaxis = { visible: false, range: [0, 1], fixedrange: true };
        layout.margin = { l: 20, r: 20, t: 5, b: 30 };
        layout.xaxis = {
          ...axis,
          range:
            l === h
              ? [l - Math.max(1, Math.abs(l) * 0.1), l + Math.max(1, Math.abs(l) * 0.1)]
              : [l - (h - l) * 0.06, h + (h - l) * 0.06],
        };
        const line = { color: accent, width: 2 };
        layout.shapes = [
          { type: 'line', x0: l, x1: h, y0: 0.5, y1: 0.5, line },
          {
            type: 'rect',
            x0: q,
            x1: u,
            y0: 0.18,
            y1: 0.82,
            line,
            fillcolor: dark ? '#49416b' : '#e4ddff',
          },
          ...[l, m, h].map((v) => ({
            type: 'line' as const,
            x0: v,
            x1: v,
            y0: v === m ? 0.18 : 0.32,
            y1: v === m ? 0.82 : 0.68,
            line,
          })),
        ];
        series = [
          {
            type: 'scatter',
            mode: 'markers',
            x: [l, q, m, u, h],
            y: [0.5, 0.5, 0.5, 0.5, 0.5],
            text: ['lowerWhisker', 'q1', 'median', 'q3', 'upperWhisker'].map(t),
            marker: { size: 14, opacity: 0 },
            hovertemplate: '%{text} · %{x}<extra></extra>',
          },
        ];
      } else if (kind === 'month' && a.months) {
        groups = a.months.map((g) => g.ids);
        layout.xaxis = { ...axis, type: 'date', tickformat: '%m/%Y' };
        series = [
          {
            type: 'scatter',
            mode: 'markers',
            marker: { color: accent, size: 9 },
            x: a.months.map((g) => g.month + '-01'),
            y: a.months.map((g) => g.mean),
            hovertemplate: '%{x|%m/%Y} · %{y}<extra></extra>',
          },
        ];
      } else if (a.pair) {
        const pair = a.pair;
        groups = pair.ids.map((i) => [i]);
        layout.xaxis = axis;
        series = [
          {
            type: 'scatter',
            mode: 'markers',
            marker: { color: accent, size: 7, opacity: 0.62 },
            x: pair.x,
            y: pair.y,
            text: pair.ids.map((i) => '#' + (i + 1)),
            hovertemplate: '%{text} · (%{x}, %{y})<extra></extra>',
          },
        ];
      }
      let active = true;
      const plotly = import('plotly.js-basic-dist-min').then((m) => m.default);
      const observer = new ResizeObserver(() => {
        if (el.clientWidth)
          void plotly.then((p) => {
            if (active) void p.Plots.resize(el);
          });
      });
      void plotly.then(async (p) => {
        if (!active) return;
        const chart = await p.newPlot(el, series, layout, { displayModeBar: false });
        if (!active) return;
        observer.observe(el);
        if (groups.length)
          chart.on('plotly_click', (e: PlotMouseEvent) => {
            const ids = groups[e.points[0].pointNumber];
            if (ids?.length) this.selected.emit(ids);
          });
      });
      cleanup(() => {
        active = false;
        observer.disconnect();
        void plotly.then((p) => p.purge(el));
      });
    });
  }
}
