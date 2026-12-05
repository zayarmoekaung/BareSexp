import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { builder, minimizeDescription, parseBareSexp } from '../src/index.js';

// Shared with python/tests/test_minimizer.py, so both languages give the same output.
const cases: Array<{ input: string; expected: string }> = JSON.parse(
  readFileSync(new URL('./fixtures/minimizer-cases.json', import.meta.url), 'utf-8'),
);

describe('minimizeDescription', () => {
  it.each(cases)('minimizes "$input"', ({ input, expected }) => {
    expect(minimizeDescription(input)).toBe(expected);
  });

  it.each(cases.filter((c) => c.input))('round-trips "$input" through minimal compile', ({ input, expected }) => {
    const result = builder.minimal().task({ name: 't', description: input }).compile({ mode: 'minimal' });
    const parsed = parseBareSexp(result.baresexp) as { description?: unknown };
    expect(String(parsed.description)).toBe(expected);
  });

  it('has no cap that cuts off the end', () => {
    const text = 'Translate the paragraph into Burmese and keep the tone formal for the 3 legal reviewers';
    expect(minimizeDescription(text).endsWith('3-legal-reviewers')).toBe(true);
  });
});
