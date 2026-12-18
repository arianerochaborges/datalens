import { Component, DestroyRef, inject, input, signal } from '@angular/core';
import { words } from './i18n';
import type { Result, Source, Step, Rule } from './model';

interface Summary {
  id: string;
  created_at: string;
  expires_at: string;
  score_version: number;
  score: number;
  row_count: number;
  column_count: number;
  duplicates: number;
  missing: number;
  spaces: number;
  invalid: number;
  operations: string[];
}

@Component({
  selector: 'dl-summaries',
  templateUrl: './summaries.html',
  styles: [
    `
      :host {
        display: block;
        min-width: 0;
      }
      .actions {
        flex-wrap: wrap;
      }
      .choices {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
        gap: 14px;
        margin: 18px 0;
      }
      label {
        display: grid;
        gap: 6px;
        font-size: 13px;
        min-width: 0;
      }
      select {
        width: 100%;
        min-width: 0;
      }
      .consent {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 14px 0;
      }
      .consent input {
        flex: none;
      }
      .danger {
        border-color: #db5361;
      }
      .scroll {
        margin: 16px 0;
      }
      .confirm {
        padding: 12px 0;
      }
    `,
  ],
})
export class Summaries {
  csrf = input.required<string>();
  file = input.required<Source>();
  steps = input.required<Step[]>();
  rules = input.required<Rule[]>();
  result = input.required<Result>();
  en = input.required<boolean>();
  consented = signal(false);
  items = signal<Summary[]>([]);
  left = signal('');
  right = signal('');
  busy = signal(false);
  feedback = signal('');
  confirming = false;
  private timer?: ReturnType<typeof setTimeout>;
  private destroy = inject(DestroyRef);
  constructor() {
    this.destroy.onDestroy(() => clearTimeout(this.timer));
    queueMicrotask(() => void this.load());
  }
  t(key: string) {
    return words[key]?.[this.en() ? 1 : 0] ?? key;
  }
  date(value: string) {
    return new Date(value).toLocaleString(this.en() ? 'en-US' : 'pt-BR');
  }
  selected(id: string) {
    return this.items().find((item) => item.id === id);
  }
  measures(item?: Summary) {
    const r = this.result();
    const values = item
      ? [
          item.score,
          item.row_count,
          item.column_count,
          item.duplicates,
          item.missing,
          item.spaces,
          item.invalid,
        ]
      : [
          r.score,
          r.total,
          r.headers.length,
          r.duplicates.length,
          r.totals.missing,
          r.totals.spaces,
          r.totals.invalid,
        ];
    return values.map((v) => v.toLocaleString(this.en() ? 'en-US' : 'pt-BR'));
  }
  labels = ['quality', 'rows', 'cols', 'duplicates', 'missing', 'spaces', 'invalid'];
  private async post<T>(path: string, body: object): Promise<T> {
    const response = await fetch('/api/v1/' + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-DataLens': '1', 'X-CSRF': this.csrf() },
      body: JSON.stringify(body),
    });
    if (!response.ok) {
      if ([401, 403].includes(response.status)) location.reload();
      throw Error(
        response.status === 409
          ? 'summaryQuota'
          : response.status === 429
            ? 'busy'
            : response.status === 404
              ? 'summaryGone'
              : 'error',
      );
    }
    return response.json();
  }
  private update(items: Summary[]) {
    clearTimeout(this.timer);
    this.confirming = false;
    this.items.set(items);
    if (!this.selected(this.left())) this.left.set(items[0]?.id ?? '');
    if (!this.selected(this.right()) || this.left() === this.right()) this.right.set('');
    if (items.length && !this.destroy.destroyed) {
      const earliest = Math.min(...items.map((i) => Date.parse(i.expires_at)));
      this.timer = setTimeout(
        () => this.update(this.items().filter((i) => Date.parse(i.expires_at) > Date.now())),
        Math.min(2147483647, Math.max(0, earliest - Date.now()) + 100),
      );
    }
  }
  async load(action: 'list' | 'save' | 'delete' = 'list', days = 1) {
    if (this.busy()) return;
    this.busy.set(true);
    this.feedback.set('');
    try {
      if (action === 'save') {
        const { data, ext, sheet } = this.file();
        const saved = await this.post<Summary>('history/save', {
          consent: true,
          days,
          data,
          ext,
          sheet,
          steps: this.steps(),
          rules: this.rules(),
        });
        this.left.set(saved.id);
        this.right.set('');
        this.update([saved, ...this.items()]);
        this.feedback.set('summarySaved');
      } else if (action === 'delete') {
        const id = this.left();
        await this.post('auth/history/delete', { id });
        this.update(this.items().filter((i) => i.id !== id));
        this.feedback.set('summaryDeleted');
      } else this.update(await this.post<Summary[]>('auth/history', {}));
    } catch (error) {
      this.feedback.set(
        error instanceof Error && ['summaryQuota', 'busy', 'summaryGone'].includes(error.message)
          ? error.message
          : 'error',
      );
    } finally {
      this.busy.set(false);
    }
  }
}
