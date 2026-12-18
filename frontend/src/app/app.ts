import { Summaries } from './summaries';
import { Account } from './account';
import { NgTemplateOutlet, KeyValuePipe } from '@angular/common';
import {
  HostListener,
  afterNextRender,
  Injector,
  Component,
  ChangeDetectorRef,
  inject,
  ElementRef,
  viewChild,
} from '@angular/core';
import {
  NavigationEnd,
  NavigationSkipped,
  Router,
  RouterLink,
  RouterOutlet,
} from '@angular/router';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import {
  LucideAngularModule,
  ChartColumn,
  LayoutDashboard,
  Table2,
  Columns3,
  ShieldCheck,
  BrushCleaning,
  History,
  FileChartColumn,
  PanelLeft,
  Sun,
  Moon,
  CircleHelp,
  Languages,
  ChevronDown,
  ChevronRight,
  ChevronLeft,
  Upload,
  Download,
  FileSpreadsheet,
  Rows3,
  Copy,
  TriangleAlert,
  Info,
  ArrowRight,
  Search,
  X,
  CloudUpload,
  Check,
  Undo2,
  Printer,
  Database,
  BookOpen,
  Activity,
  Globe,
  CheckCheck,
  Filter,
} from 'lucide-angular';
import { Exploration } from './explore';
import type { Rule, Analysis, Finding } from './model';
import { Chart } from './chart';
import { words } from './i18n';
import {
  Source,
  Preview,
  Result,
  TablePage,
  Step,
  request,
  encode,
  download,
  kinds,
  Kind,
  Column,
} from './model';
import { Insight, recommendations } from './insights';
interface Detection {
  column: string;
  used: number;
  excluded: number;
  bounds: number[] | null;
  factor: number;
  z: number;
  contamination: number;
  found: { id: number; value: number; z: number; score: number; flags: boolean[] }[];
}
@Component({
  selector: 'app-root',
  imports: [
    NgTemplateOutlet,
    KeyValuePipe,
    RouterLink,
    RouterOutlet,
    ReactiveFormsModule,
    LucideAngularModule,
    Chart,
    Exploration,
    Account,
    Summaries,
  ],
  templateUrl: './app.html',
})
export class App {
  Math = Math;
  indexes(data: Preview | TablePage) {
    return data.rows.map((_, i) => i);
  }
  icons = {
    PanelLeft,
    Sun,
    Moon,
    CircleHelp,
    Languages,
    ChevronDown,
    ChevronRight,
    ChevronLeft,
    Upload,
    Download,
    FileSpreadsheet,
    Rows3,
    Columns3,
    Copy,
    TriangleAlert,
    Info,
    ArrowRight,
    Search,
    X,
    CloudUpload,
    Check,
    Undo2,
    Printer,
    Database,
    BookOpen,
    Activity,
    Globe,
    CheckCheck,
    Filter,
  };
  nav = [
    { id: 'home', icon: LayoutDashboard },
    { id: 'data', icon: Table2 },
    { id: 'profile', icon: Columns3 },
    { id: 'explore', icon: ChartColumn },
    { id: 'audit', icon: ShieldCheck },
    { id: 'clean', icon: BrushCleaning },
    { id: 'anomalies', icon: Activity },
    { id: 'history', icon: History },
    { id: 'report', icon: FileChartColumn },
  ];
  router = inject(Router);
  cd = inject(ChangeDetectorRef);
  modal = viewChild.required<ElementRef<HTMLDialogElement>>('modal');
  page = 'home';
  panel = '';
  error = '';
  loading = false;
  menu = false;
  private readonly mobileMedia = window.matchMedia('(max-width: 980px)');
  mobile = this.mobileMedia.matches;
  private readonly injector = inject(Injector);
  private readonly navStart = viewChild<ElementRef<HTMLAnchorElement>>('navStart');
  private readonly navToggle = viewChild<ElementRef<HTMLButtonElement>>('navToggle');
  private readonly pageHeading = viewChild<ElementRef<HTMLHeadingElement>>('pageHeading');
  private navigated = false;
  private modalOpener?: HTMLElement;
  notice = '';
  dark = localStorage.getItem('theme') === 'dark';
  en = localStorage.getItem('lang') === 'en';
  source?: Source;
  result?: Result;
  original?: Result;
  pending?: Source;
  preview?: Preview;
  candidate?: Result;
  proposed!: Step;
  match = new FormControl('', { nonNullable: true });
  targetType = new FormControl('number', { nonNullable: true });
  additional: string[] = [];
  examples: { id: number; before: string; after: string | null }[] = [];
  types = ['number', 'date', 'boolean', 'text'];
  toggleKey(name: string) {
    this.additional = this.additional.includes(name)
      ? this.additional.filter((v) => v !== name)
      : [...this.additional, name];
  }
  get canPreview() {
    if (this.loading) return false;
    if (this.op.value === 'removeColumn') return this.result!.headers.length > 1;
    if (this.op.value === 'replace') return this.match.value.length > 0;
    return !['rename', 'fill'].includes(this.op.value) || !!this.value.value.trim();
  }
  describeStep(step: Step) {
    let detail = step.value;
    if (step.op === 'convert') detail = this.t(step.value);
    if (step.op === 'replace')
      detail = '“' + step.match + '” → ' + (step.value ? '“' + step.value + '”' : this.t('blank'));
    return [this.t(step.op), step.key, detail].filter(Boolean).join(' · ');
  }
  numeric: string[] = [];
  detection?: Detection;
  insights: Insight[] = [];
  generated = new Date();
  analysis?: Analysis;
  measure = new FormControl('', { nonNullable: true });
  bins = new FormControl(12, { nonNullable: true });
  central = new FormControl(false, { nonNullable: true });
  other = new FormControl('', { nonNullable: true });
  calendar = new FormControl('', { nonNullable: true });
  dates: string[] = [];
  ruleKind = new FormControl('range', { nonNullable: true });
  ruleColumn = new FormControl('', { nonNullable: true });
  minimum = new FormControl<number | null>(null);
  maximum = new FormControl<number | null>(null);
  allowed = new FormControl('', { nonNullable: true });

  variable = new FormControl('', { nonNullable: true });
  factor = new FormControl(1.5, { nonNullable: true });
  z = new FormControl(3, { nonNullable: true });
  contamination = new FormControl(1, { nonNullable: true });
  log: { step: Step; time: Date; score: number }[] = [];
  created = new Date();
  op = new FormControl('dedupe', { nonNullable: true });
  key = new FormControl('', { nonNullable: true });
  value = new FormControl('', { nonNullable: true });
  search = new FormControl('', { nonNullable: true });
  table?: TablePage;
  scope = new FormControl('', { nonNullable: true });
  size = new FormControl(10, { nonNullable: true });
  pageError = '';
  private generation = 0;
  private timer?: ReturnType<typeof setTimeout>;
  private queue = Promise.resolve();
  offset = 0;
  filter?: Set<number>;
  filterName = '';
  chartPage = 0;
  kinds = kinds;
  dims = ['complete', 'unique', 'consistent', 'valid'];
  ops = [
    'dedupe',
    'drop',
    'trim',
    'upper',
    'lower',
    'fill',
    'meanFill',
    'medianFill',
    'modeFill',
    'isoDate',
    'rename',
    'removeColumn',
    'replace',
    'convert',
  ];
  labels = this.kinds.map((k) => this.t(k));
  chartCols: Column[] = [];

  constructor() {
    this.op.valueChanges.subscribe(() => {
      this.value.reset();
      this.match.reset();
    });
    this.ruleColumn.valueChanges.subscribe(() => (this.additional = []));
    this.ruleKind.valueChanges.subscribe(() => (this.additional = []));
    this.preferences();
    this.router.events.subscribe((e) => {
      if (e instanceof NavigationSkipped && this.mobile && this.menu) {
        this.menu = false;
        this.cd.markForCheck();
        afterNextRender(() => this.focusContent(), { injector: this.injector });
      }
      if (e instanceof NavigationEnd) {
        this.page = e.urlAfterRedirects.slice(1) || 'home';
        // Keep the desktop sidebar preference when switching routes.
        if (this.mobile) this.menu = false;
        if (this.navigated) {
          afterNextRender(() => this.focusContent(), { injector: this.injector });
        }
        this.navigated = true;
        this.notice = '';
        this.error = '';
        if (this.page !== 'data') this.filter = undefined;
        this.resetTable();
        if (this.page === 'report') this.generated = new Date();
        if (this.page === 'explore' && !this.analysis) this.explore();
        window.scrollTo(0, 0);
        this.cd.markForCheck();
      }
    });
    this.search.valueChanges.subscribe(() => this.updateRows(0, 300));
    this.scope.valueChanges.subscribe(() => this.updateRows());
    this.size.valueChanges.subscribe(() => this.updateRows());
    void this.demo().then(() => {
      if (this.page === 'explore' && !this.analysis) this.explore();
    });
  }
  preferences() {
    document.documentElement.classList.toggle('dark', this.dark);
    document.documentElement.lang = this.locale;
    localStorage.setItem('theme', this.dark ? 'dark' : 'light');
    localStorage.setItem('lang', this.en ? 'en' : 'pt');
    this.labels = this.kinds.map((k) => this.t(k));
  }
  rowNumbers(ids: number[]) {
    return ids.map((i) => i + 1).join(', ');
  }
  get locale() {
    return this.en ? 'en-US' : 'pt-BR';
  }
  t(k: string) {
    return words[k]?.[this.en ? 1 : 0] ?? k;
  }
  n(v: number | null) {
    return v === null ? '—' : v.toLocaleString(this.locale, { maximumFractionDigits: 3 });
  }
  date(v: Date) {
    return v.toLocaleString(this.locale);
  }
  get steps() {
    return this.log.map((x) => x.step);
  }
  get step() {
    return {
      op: this.op.value,
      key: this.needsKey ? this.key.value : '',
      value:
        this.op.value === 'convert'
          ? this.targetType.value
          : ['rename', 'fill', 'replace'].includes(this.op.value)
            ? this.value.value
            : '',
      match: this.op.value === 'replace' ? this.match.value : undefined,
    };
  }
  get needsKey() {
    return !['drop', 'dedupe'].includes(this.op.value);
  }
  async task(job: () => Promise<void>) {
    if (this.loading) return;
    this.loading = true;
    this.error = '';
    this.notice = '';
    try {
      await job();
    } catch (e) {
      const code = e instanceof Error ? e.message : '';
      this.error =
        ({ invalid: 'invalidFile', empty: 'emptyError' } as Record<string, string>)[code] ||
        ([
          'header',
          'conversion',
          'lastColumn',
          'match',
          'unsuitable',
          'sample',
          'formula',
          'limit',
          'busy',
          'invalidFile',
        ].includes(code)
          ? code
          : 'error');
    } finally {
      this.loading = false;
      this.cd.markForCheck();
    }
  }
  focusContent() {
    this.pageHeading()?.nativeElement.focus();
  }

  toggleNavigation() {
    this.menu = !this.menu;
    if (this.mobile && this.menu) {
      afterNextRender(() => this.navStart()?.nativeElement.focus(), { injector: this.injector });
    }
  }

  @HostListener('document:keydown.escape')
  closeMobileNav() {
    if (!this.mobile || !this.menu || document.querySelector('dialog[open]')) return;
    this.menu = false;
    afterNextRender(() => this.navToggle()?.nativeElement.focus(), { injector: this.injector });
  }

  open(panel: string) {
    this.panel = panel;
    this.error = '';
    if (this.mobile) this.menu = false;
    if (panel === 'upload') {
      this.preview = undefined;
      this.pending = undefined;
    }
    const dialog = this.modal().nativeElement;
    if (!dialog.open) {
      this.modalOpener =
        document.activeElement instanceof HTMLElement ? document.activeElement : undefined;
      dialog.showModal();
    }
  }
  close() {
    const dialog = this.modal().nativeElement;
    if (dialog.open) {
      dialog.close();
      const opener = this.modalOpener;
      this.modalOpener = undefined;
      afterNextRender(
        () => {
          if (opener?.getClientRects().length) opener.focus();
          else this.navToggle()?.nativeElement.focus();
        },
        { injector: this.injector },
      );
    }
    this.panel = '';
    this.error = '';
    this.pending = undefined;
    this.preview = undefined;
    this.candidate = undefined;
  }
  demo() {
    return this.task(async () => {
      const response = await fetch('/api/v1/demo');
      if (!response.ok) throw Error();
      const file = {
        name: 'vendas.csv',
        ext: 'csv',
        sheet: '',
        data: await encode(await response.blob()),
        demo: true,
      };
      this.load(file, await request<Result>(file, []));
    });
  }
  load(file: Source, result: Result) {
    this.source = file;
    this.original = result;
    this.log = [];
    this.created = new Date();
    this.key.setValue(result.headers[0]);
    this.op.setValue('dedupe');
    this.value.reset();
    this.allowed.reset();
    this.minimum.reset();
    this.maximum.reset();
    this.setResult(result);
    this.close();
  }
  setResult(result: Result) {
    const oldIndex = this.result?.headers.indexOf(this.key.value) ?? -1;
    const origin = this.result?.origins[oldIndex];
    const index = origin === undefined ? -1 : result.origins.indexOf(origin);
    this.key.setValue(result.headers[index] ?? result.headers[0]);
    this.value.reset();
    this.match.reset();
    this.result = result;
    this.insights = recommendations(result);
    this.detection = undefined;
    this.numeric = result.columns.filter((c) => c.kind === 'number').map((c) => c.name);
    this.variable.setValue(this.numeric[0] ?? '');
    this.analysis = undefined;
    this.measure.setValue(this.numeric[0] ?? '');
    this.ruleColumn.setValue(this.numeric[0] ?? result.headers[0]);
    this.other.setValue(this.numeric[1] ?? '');
    this.dates = result.columns.filter((c) => c.kind === 'date').map((c) => c.name);
    this.calendar.setValue(this.dates[0] ?? '');
    this.central.reset();
    this.bins.reset();
    this.filter = undefined;
    this.resetTable();
    this.chart(0);
  }
  @HostListener('window:resize')
  resize() {
    if (this.mobile !== this.mobileMedia.matches) {
      this.mobile = this.mobileMedia.matches;
      this.menu = false;
    }
    if (this.result) this.chart(this.chartPage);
  }
  get chartSize() {
    return innerWidth < 600 ? 4 : 8;
  }
  chart(index: number) {
    this.chartPage = index;
    this.chartCols = this.result!.columns.slice(index, index + this.chartSize);
  }
  select(file?: File) {
    if (!file) return;
    this.preview = undefined;
    this.pending = undefined;
    void this.task(async () => {
      const ext = file.name.split('.').pop()?.toLowerCase() ?? '';
      if (!file.name.includes('.') || !['csv', 'xlsx', 'json'].includes(ext))
        throw Error('invalidFile');
      if (file.size > 2000000) throw Error('limit');
      this.pending = { ext, name: file.name, data: await encode(file), sheet: '', demo: false };
      this.preview = await request<Preview>(this.pending, [], true);
      this.pending.sheet = this.preview.sheets[0] || '';
    });
  }
  sheet(name: string) {
    const next = { ...this.pending!, sheet: name };
    this.pending = next;
    void this.task(async () => {
      try {
        this.preview = await request<Preview>(next, [], true);
      } catch (e) {
        this.preview = undefined;
        this.pending = undefined;
        throw e;
      }
    });
  }
  analyze() {
    void this.task(async () => {
      const file = this.pending!;
      this.load(file, await request<Result>(file, []));
      void this.router.navigateByUrl('/');
    });
  }
  explore() {
    if (!this.numeric.length || this.loading) return;
    const column = this.measure.value;
    const exploration = {
      column,
      bins: this.bins.value,
      central: this.central.value,
      other: this.other.value && this.other.value !== column ? this.other.value : undefined,
      calendar: this.calendar.value || undefined,
    };
    void this.task(async () => {
      this.analysis = await request<Analysis>(this.source!, this.steps, false, '', undefined, {
        exploration,
      });
    });
  }
  get rules() {
    return this.result?.findings.map((f) => f.rule) ?? [];
  }
  applyRules(rules: Rule[]) {
    void this.task(async () => {
      this.result = await request<Result>(this.source!, this.steps, false, '', undefined, {
        rules,
      });
      this.insights = recommendations(this.result);
      this.notice = 'changed';
    });
  }
  addRule() {
    const column = this.ruleColumn.value,
      kind = this.ruleKind.value;
    const result = this.result!;
    const origin = (label: string) => result.origins[result.headers.indexOf(label)];
    const rule: Rule = { column: origin(column), kind };
    if (kind === 'key') rule.additional = this.additional.map(origin);
    if (kind === 'range') {
      rule.low = this.minimum.value;
      rule.high = this.maximum.value;
      if (
        rule.low === null ||
        rule.high === null ||
        rule.low > rule.high ||
        Math.max(Math.abs(rule.low), Math.abs(rule.high)) > 1e100
      ) {
        this.error = 'ruleError';
        return;
      }
    } else if (kind === 'allowed') {
      rule.allowed = [
        ...new Set(
          this.allowed.value
            .split('|')
            .map((v) => v.trim())
            .filter(Boolean),
        ),
      ];
      if (
        !rule.allowed.length ||
        rule.allowed.length > 50 ||
        rule.allowed.some((v) => v.length > 120)
      ) {
        this.error = 'ruleError';
        return;
      }
    }
    this.applyRules([...this.rules, rule]);
  }
  removeRule(index: number) {
    this.applyRules(this.rules.filter((_, i) => i !== index));
  }
  describe({ rule, labels }: Finding) {
    const detail =
      rule.kind === 'range'
        ? this.n(rule.low ?? null) + ' … ' + this.n(rule.high ?? null)
        : (rule.allowed?.join(' | ') ?? '');
    return [labels.join(' + '), this.t(rule.kind), detail].filter(Boolean).join(' · ');
  }
  detect() {
    void this.task(async () => {
      this.detection = undefined;
      const settings = {
        column: this.variable.value,
        factor: this.factor.value,
        z: this.z.value,
        contamination: this.contamination.value / 100,
      };
      this.detection = await request<Detection>(this.source!, this.steps, false, '', settings);
    });
  }
  inspectDetection(d: Detection) {
    this.inspect(
      d.found.map((row) => row.id),
      d.column + ' · ' + this.t('anomalies'),
    );
  }
  simulate() {
    void this.task(async () => {
      this.proposed = this.step;
      this.candidate = await request<Result>(
        this.source!,
        [...this.steps, this.proposed],
        false,
        '',
        undefined,
        { rules: this.rules },
      );
      this.examples = this.candidate.examples;
      this.open('compare');
    });
  }
  apply() {
    this.log.push({ step: this.proposed, score: this.candidate!.score, time: new Date() });
    this.setResult(this.candidate!);
    this.close();
    this.notice = 'changed';
  }
  undo() {
    void this.task(async () => {
      const result =
        this.log.length === 1 && !this.rules.length
          ? this.original!
          : await request<Result>(this.source!, this.steps.slice(0, -1), false, '', undefined, {
              rules: this.rules,
            });
      this.log.pop();
      this.setResult(result);
      this.notice = 'changed';
    });
  }
  inspect(ids: number[], name: string) {
    this.filter = new Set(ids);
    this.filterName = name;
    if (this.page === 'data') this.resetTable();
    else void this.router.navigateByUrl('/data');
  }
  clear() {
    this.filter = undefined;
    this.updateRows();
  }
  resetTable() {
    this.search.reset('', { emitEvent: false });
    this.scope.reset('', { emitEvent: false });
    this.size.reset(10, { emitEvent: false });
    this.updateRows();
  }
  updateRows(offset = 0, delay = 0) {
    const version = ++this.generation;
    clearTimeout(this.timer);
    this.offset = offset;
    this.pageError = '';
    this.table = undefined;
    const result = this.result;
    const file = this.source;
    if (!file || !result || !['home', 'data'].includes(this.page)) return;
    const limit = this.size.value;
    const query = this.search.value;
    if (!this.filter && !query && !offset && limit === 10) {
      this.table = {
        headers: result.headers,
        rows: result.rows,
        ids: result.ids,
        total: result.total,
        offset,
        limit,
      };
      return;
    }
    const page = {
      offset,
      limit,
      query,
      column: this.scope.value || undefined,
      ids: this.filter ? [...this.filter] : undefined,
    };
    const steps = this.steps;
    this.timer = setTimeout(() => {
      this.queue = this.queue.then(async () => {
        if (version !== this.generation) return;
        try {
          const data = await request<TablePage>(file, steps, false, '', undefined, { page });
          if (version === this.generation) this.table = data;
        } catch (error) {
          if (version === this.generation)
            this.pageError = error instanceof Error && error.message === 'busy' ? 'busy' : 'error';
        } finally {
          this.cd.markForCheck();
        }
      });
    }, delay);
  }
  counts(r: Result) {
    return [r.total, r.headers.length, r.totals.missing, r.duplicates.length];
  }
  metrics = ['rows', 'cols', 'nulls', 'duplicates'];
  metricIcons = [Rows3, Columns3, TriangleAlert, Copy];
  export(format: string) {
    void this.task(async () => {
      const name = 'DataLens-' + this.source!.name.replace(/[^a-z0-9_.-]/gi, '_');
      if (format === 'json') {
        download(
          JSON.stringify(
            {
              created: this.created,
              generated: new Date(),
              dataset: this.source!.name,
              sheet: this.source!.sheet,
              log: this.log,
              originalScore: this.original!.score,
              originalDimensions: this.original!.dimensions,
              insights: this.insights,
              detection: this.detection,
              exploration: this.analysis,
              result: await request<Result>(this.source!, this.steps, false, '', undefined, {
                rules: this.rules,
                compact: false,
              }),
            },
            null,
            2,
          ),
          name + '.json',
        );
      } else {
        const data =
          format === 'original'
            ? this.source!.data
            : (await request<{ file: string }>(this.source!, this.steps, false, format)).file;
        download(
          Uint8Array.from(atob(data), (c) => c.charCodeAt(0)),
          format === 'original' ? name : name + '.' + format,
        );
      }
      this.close();
    });
  }
  // Plotly stores screen dimensions on its SVG. Supply a coordinate system
  // before print layout so the chart scales with the page instead of clipping.
  @HostListener('window:beforeprint')
  fitPrintCharts() {
    for (const svg of document.querySelectorAll<SVGSVGElement>('main svg.main-svg')) {
      const w = svg.getAttribute('width'),
        h = svg.getAttribute('height');
      if (w && h) svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
    }
  }
  @HostListener('window:afterprint')
  restoreCharts() {
    for (const svg of document.querySelectorAll('main svg.main-svg'))
      svg.removeAttribute('viewBox');
  }
  print() {
    this.generated = new Date();
    this.cd.detectChanges();
    window.print();
  }
  issue(col: Column, k: Kind) {
    this.inspect(col.issues[k], col.name + ' · ' + this.t(k));
  }
}
