import type { FormattingRule } from '@dibaso/ui-contracts';

type Row = Record<string, unknown>;

function evalSimple(expr: string, row: Row): boolean {
  // Minimal safe evaluator: supports "field == 'value'" and "field != 'value'" and numeric compares.
  // This is intentionally limited for the public boilerplate.
  const m = expr.match(/^([a-zA-Z0-9_]+)\s*(==|!=|>=|<=|>|<)\s*['"]?(.+?)['"]?$/);
  if (!m) return false;
  const [, field, op, raw] = m;
  const left = row[field];
  const rightNum = Number(raw);
  const right = Number.isNaN(rightNum) ? raw : rightNum;
  switch (op) {
    case '==': return left === right;
    case '!=': return left !== right;
    case '>': return Number(left) > Number(right);
    case '<': return Number(left) < Number(right);
    case '>=': return Number(left) >= Number(right);
    case '<=': return Number(left) <= Number(right);
    default: return false;
  }
}

export function buildCellClassRules(rules: FormattingRule[] | undefined) {
  if (!rules?.length) return undefined;
  const out: Record<string, (p: { data: Row }) => boolean> = {};
  for (const rule of rules) {
    if (rule.styleClass) {
      out[rule.styleClass] = (p) => evalSimple(rule.expr, p.data ?? {});
    }
  }
  return out;
}

export function matchingInlineStyle(rules: FormattingRule[] | undefined, row: Row): Record<string, string> {
  const style: Record<string, string> = {};
  if (!rules) return style;
  for (const rule of rules) {
    if (rule.style && evalSimple(rule.expr, row)) {
      Object.assign(style, rule.style);
    }
  }
  return style;
}
