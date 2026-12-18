import { describe, it, expect } from 'vitest';
import { words } from './i18n';
import { kinds } from './model';
describe('Locales', () => {
  it('names every issue in both languages', () => {
    for (const kind of kinds) expect(words[kind].every(Boolean)).toBe(true);
  });
});

import { recommendations } from './insights';
import type { Result } from './model';
describe('Audit recommendations', () => {
  it('prioritizes explicit constraints and links affected rows without mutating results', () => {
    const r = {
      total: 3,
      ids: [0, 1, 2],
      duplicates: [2],
      findings: [
        { labels: ['x'], active: true, rule: { kind: 'range', column: 'x' }, ids: [0], checked: 2 },
      ],
      columns: [{ name: 'x', issues: { missing: [0, 1], spaces: [], invalid: [] } }],
    } as unknown as Result;
    const before = structuredClone(r);
    const entries = recommendations(r);
    expect(entries.map((e) => e.kind)).toEqual(['range', 'missing', 'duplicates']);
    expect(entries[0].ids).toEqual([0]);
    expect(r).toEqual(before);
  });
  it('omits advice without evidence', () => {
    expect(
      recommendations({ ids: [0], findings: [], columns: [], duplicates: [] } as unknown as Result),
    ).toEqual([]);
  });
});
