export interface Source {
  name: string;
  ext: string;
  data: string;
  sheet: string;
  demo: boolean;
}
export interface Step {
  match?: string;
  op: string;
  key: string;
  value: string;
}
export const kinds = ['missing', 'spaces', 'invalid'] as const;
export type Kind = (typeof kinds)[number];
export interface Column {
  explicit: boolean;
  name: string;
  kind: string;
  unique: number;
  count: number;
  top: [string, number][];
  stats: Record<string, number>;
  issues: Record<Kind, number[]>;
}
export interface TablePage {
  headers: string[];
  rows: string[][];
  ids: number[];
  total: number;
  offset: number;
  limit: number;
}
export interface Preview {
  total: number;
  examples: { id: number; before: string; after: string | null }[];
  origins: string[];
  rows: string[][];
  headers: string[];
  sheets: string[];
  ids: number[];
}
export interface Result extends Preview {
  replacements: (string | null)[];
  findings: Finding[];
  columns: Column[];
  duplicates: number[];
  totals: Record<Kind, number>;
  dimensions: (number | null)[];
  score: number;
  history: number[][];
}
export async function request<T>(
  file: Source,
  steps: Step[],
  preview = false,
  format = '',
  detection?: { column: string; factor: number; z: number; contamination: number },
  options?: {
    compact?: boolean;
    page?: { offset: number; limit: number; query: string; column?: string; ids?: number[] };
    exploration?: Selection;
    rules?: Rule[];
  },
): Promise<T> {
  const response = await fetch('/api/v1/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      data: file.data,
      ext: file.ext,
      sheet: file.sheet,
      steps,
      preview,
      export: format,
      detection,
      compact: true,
      ...options,
    }),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'invalidFile');
  return result;
}
export function encode(file: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const r = new FileReader();
    r.onload = () => resolve(String(r.result).split(',')[1]);
    r.onerror = () => reject(Error('invalidFile'));
    r.readAsDataURL(file);
  });
}
export function download(bytes: BlobPart, name: string) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([bytes], { type: 'application/octet-stream' }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 3000);
}

export interface Rule {
  additional?: string[];
  kind: string;
  column: string;
  low?: number | null;
  high?: number | null;
  allowed?: string[];
}
export interface Finding {
  labels: string[];
  active: boolean;
  rule: Rule;
  ids: number[];
  checked: number;
}
export interface Selection {
  column: string;
  bins: number;
  central: boolean;
  other?: string;
  calendar?: string;
}
export interface Analysis {
  column: string;
  used: number;
  excluded: number;
  requested: number;
  central: boolean;
  bins: { low: number; high: number; ids: number[] }[];
  stats: Record<string, number>;
  mode: number | null;
  whiskers: [number, number];
  outliers: number[];
  pair?: {
    names: string[];
    matrix: { n: number; r: number | null }[][];
    ids: number[];
    x: number[];
    y: number[];
  };
  calendar?: string;
  months?: { month: string; mean: number; ids: number[] }[];
}
