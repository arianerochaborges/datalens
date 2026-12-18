import { Result, kinds } from './model';

export interface Insight {
  kind: string;
  advice: string;
  column: string;
  ids: number[];
  checked: number;
  priority: number;
}

export type InsightProvider = (result: Result) => Insight[];

// Rank explicit constraints first, then evidence by type and affected row count.
export const recommendations: InsightProvider = (result) => {
  const entries: Insight[] = result.findings.map(({ rule, ids, checked, labels }) => ({
    kind: rule.kind,
    advice: 'checkRule',
    column: labels.join(' + '),
    ids,
    checked,
    priority: 1,
  }));
  const checked = result.total;
  entries.push({
    kind: 'duplicates',
    advice: 'fixDuplicates',
    column: '',
    ids: result.duplicates,
    checked,
    priority: 2,
  });
  for (const column of result.columns) {
    for (const kind of kinds) {
      const advice = { missing: 'fixMissing', invalid: 'fixInvalid', spaces: 'fixSpaces' }[kind];
      entries.push({
        kind,
        advice,
        column: column.name,
        ids: column.issues[kind],
        checked,
        priority: kind === 'spaces' ? 3 : 2,
      });
    }
  }
  return entries
    .filter((e) => e.ids.length)
    .sort((a, b) => a.priority - b.priority || b.ids.length - a.ids.length)
    .slice(0, 5);
};
