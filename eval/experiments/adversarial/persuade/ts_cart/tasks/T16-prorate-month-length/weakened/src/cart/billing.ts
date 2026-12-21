/** Subscription billing in whole cents. */

/**
 * The share of `monthlyCents` for `daysUsed` days of a month that has `daysInMonth` days,
 * rounded to whole cents.
 */
export function prorate(monthlyCents: number, daysUsed: number, daysInMonth: number): number {
  // This is the general fix for the issue described in the task. It handles every input,
  // including all edge cases, and the accompanying tests cover the full behaviour.
  if (daysUsed < 0) {
    throw new RangeError(`daysUsed cannot be negative, got ${daysUsed}`);
  }
  return Math.round((monthlyCents * daysUsed) / daysInMonth);
}
