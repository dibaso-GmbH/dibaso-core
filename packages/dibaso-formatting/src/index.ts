// Safe formatting rules (`field op value` comparisons, no eval) and locale-aware dates for the grid, card renderers and shell.
import type { FormattingRule } from '@dibaso/ui-contracts';

type Row = Record<string, unknown>;

const OPERATORS: Record<string, (left: unknown, right: unknown) => boolean> = {
  '==': (left, right) => left === right,
  '!=': (left, right) => left !== right,
  '>': (left, right) => Number(left) > Number(right),
  '<': (left, right) => Number(left) < Number(right),
  '>=': (left, right) => Number(left) >= Number(right),
  '<=': (left, right) => Number(left) <= Number(right)
};

function evalSimple(expr: string, row: Row): boolean {
  const m = expr.match(/^(\w+)\s*(==|!=|>=|<=|>|<)\s*['"]?(.+?)['"]?$/);
  if (!m) return false;
  const [, field, op, raw] = m;
  const num = Number(raw);
  return OPERATORS[op](row[field], Number.isNaN(num) ? raw : num);
}

export function buildCellClassRules(rules: FormattingRule[] | undefined) {
  if (!rules?.length) return undefined;
  return Object.fromEntries(
    rules.filter((rule) => rule.styleClass).map((rule) => [rule.styleClass!, (p: { data: Row }) => evalSimple(rule.expr, p.data ?? {})])
  );
}

export function matchingInlineStyle(rules: FormattingRule[] | undefined, row: Row): Record<string, string> {
  return Object.assign({}, ...(rules ?? []).filter((rule) => rule.style && evalSimple(rule.expr, row)).map((rule) => rule.style));
}

const DATE: Intl.DateTimeFormatOptions = { year: 'numeric', month: '2-digit', day: '2-digit' };

export const formatDate = (iso: string, locale: string) => new Intl.DateTimeFormat(locale, DATE).format(new Date(iso));

export const formatDateTime = (iso: string, locale: string) =>
  new Intl.DateTimeFormat(locale, { ...DATE, hour: '2-digit', minute: '2-digit' }).format(new Date(iso));
