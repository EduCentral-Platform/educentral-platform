const percentFormatter = new Intl.NumberFormat('es-CO', {
  style: 'percent',
  maximumFractionDigits: 1,
})

/** Formatea una proporción (0–1) como porcentaje. `null` significa dato desconocido. */
export function formatPercent(value: number | null): string {
  if (value === null) {
    return 'N/D'
  }

  return percentFormatter.format(value)
}
