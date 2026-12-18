import { Component, input, output } from '@angular/core';
import { KeyValuePipe } from '@angular/common';
import { ExploreChart } from './explore-chart';
import { Analysis } from './model';
import { words } from './i18n';

@Component({
  selector: 'dl-exploration',
  imports: [ExploreChart, KeyValuePipe],
  templateUrl: './explore.html',
  styles: `
    :host {
      display: grid;
      gap: var(--gap);
      grid-template-columns: minmax(0, 1fr);
      min-width: 0;
    }
    .summary {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(118px, 1fr));
      gap: 16px;
    }
    .summary span {
      display: grid;
      gap: 3px;
      color: var(--muted);
      font-size: 13px;
    }
    .summary b {
      font-size: 19px;
      color: var(--ink);
    }
    .grid {
      display: grid;
      grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
      gap: var(--gap);
    }
    summary {
      color: var(--accent);
      font-weight: 550;
    }
    table td button {
      min-height: 24px;
    }
    h2 {
      flex-wrap: wrap;
    }
    .matrix td {
      text-align: center;
    }
    @media (max-width: 1100px) {
      .grid {
        grid-template-columns: minmax(0, 1fr);
      }
    }
    @media print {
      :host {
        display: block;
      }
      .summary {
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }
      .summary b {
        font-size: 15px;
      }
      .grid {
        display: block;
      }
      details {
        display: none;
      }
    }
  `,
})
export class Exploration {
  readonly Math = Math;
  data = input.required<Analysis>();
  en = input(false);
  dark = input(false);
  selected = output<number[]>();
  t(k: string) {
    return words[k][this.en() ? 1 : 0];
  }
  n(v: number | null) {
    return v === null
      ? '—'
      : v.toLocaleString(this.en() ? 'en-US' : 'pt-BR', { maximumSignificantDigits: 8 });
  }
  total(groups: { ids: number[] }[]) {
    return groups.reduce((sum, g) => sum + g.ids.length, 0);
  }
  color(r: number | null) {
    return r === null
      ? 'transparent'
      : (r < 0 ? 'rgba(230,119,62,' : 'rgba(115,89,237,') + Math.abs(r) * 0.25 + ')';
  }
}
