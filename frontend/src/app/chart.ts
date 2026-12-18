import { Component, ElementRef, viewChild, input, effect } from '@angular/core';
import { Column, kinds } from './model';
@Component({
  selector: 'dl-chart',
  template: '<div #plot></div>',
  styles: ':host,div{display:block;min-width:0;height:218px;overflow:hidden}',
})
export class Chart {
  columns = input.required<Column[]>();
  labels = input.required<string[]>();
  dark = input(false);
  plot = viewChild.required<ElementRef<HTMLDivElement>>('plot');
  constructor() {
    effect((cleanup) => {
      const node = this.plot().nativeElement,
        cols = this.columns(),
        labels = this.labels(),
        dark = this.dark();
      let active = true;
      const plotly = import('plotly.js-basic-dist-min').then((m) => m.default);
      const observer = new ResizeObserver(() => {
        if (node.clientWidth)
          void plotly.then((p) => {
            if (active) p.Plots.resize(node);
          });
      });
      void plotly.then((p) => {
        if (!active) return;
        const names = cols.map((c) => c.name.replace(/[<>&$]/g, ' ').slice(0, 12));
        void p
          .newPlot(
            node,
            kinds.map((key, i) => ({
              type: 'bar',
              x: cols.map((_, j) => j),
              y: cols.map((c) => c.issues[key].length),
              name: labels[i],
              marker: { color: ['#7461ef', '#ffb65b', '#25b9ae'][i] },
              hovertemplate: labels[i] + ' · %{y}<extra></extra>',
            })),
            {
              barmode: 'stack',
              bargap: 0.53,
              ...{ barcornerradius: 5 },
              margin: { t: 10, b: 40, l: 34, r: 8 },
              paper_bgcolor: 'transparent',
              plot_bgcolor: 'transparent',
              showlegend: false,
              font: { family: 'Inter Variable', size: 11, color: dark ? '#c4ccdd' : '#64728a' },
              xaxis: {
                tickmode: 'array',
                tickvals: cols.map((_, j) => j),
                ticktext: names,
                tickangle: names.some((n) => n.length * 6.3 > (node.clientWidth - 40) / cols.length)
                  ? -35
                  : 0,
                showgrid: false,
                fixedrange: true,
                automargin: true,
              },
              yaxis: {
                gridcolor: dark ? '#39445a' : '#e6eaf1',
                griddash: 'dot',
                zeroline: false,
                rangemode: 'tozero',
                fixedrange: true,
                nticks: 6,
                tickformat: '~g',
              },
            },
            { displayModeBar: false, scrollZoom: false },
          )
          .then(() => {
            if (active) observer.observe(node);
          });
      });
      cleanup(() => {
        active = false;
        observer.disconnect();
        void plotly.then((p) => p.purge(node));
      });
    });
  }
}
