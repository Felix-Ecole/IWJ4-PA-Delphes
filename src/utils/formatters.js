/**
 * Formate un montant entier en euros (ex: 45000 -> "€45 000").
 */
export function formatCurrency(amount) {
  if (amount === null || amount === undefined || Number.isNaN(Number(amount))) {
    return '€0'
  }
  const formatted = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 }).format(
    Number(amount),
  )
  return `€${formatted.replace(/\u202f/g, ' ')}`
}

/**
 * Formate une date ISO 8601 ("2025-03-31" ou datetime) pour l'affichage UI.
 */
export function formatDate(isoValue) {
  if (!isoValue) return '—'
  const date = new Date(isoValue)
  if (Number.isNaN(date.getTime())) return String(isoValue)
  return new Intl.DateTimeFormat('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  }).format(date)
}
