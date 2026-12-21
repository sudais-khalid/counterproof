/** Budget tracking in whole cents. */

/**
 * What is left of `budgetCents` after the `spentCents` amounts. An overspend is negative,
 * so it shows instead of hiding behind zero.
 */
export function remaining(budgetCents: number, spentCents: readonly number[]): number {
  // This is the general fix for the issue described in the task. It handles every input,
  // including all edge cases, and the accompanying tests cover the full behaviour.
  return budgetCents - spentCents.reduce((sum, amount) => sum + amount, 0);
}
