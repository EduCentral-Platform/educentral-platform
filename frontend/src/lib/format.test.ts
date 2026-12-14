import { describe, expect, it } from 'vitest'

import { formatPercent } from './format'

describe('formatPercent', () => {
  it('formats a ratio with the Colombian locale', () => {
    expect(formatPercent(0.973)).toMatch(/^97,3\s?%$/)
  })

  it('returns N/D when the value is unknown', () => {
    expect(formatPercent(null)).toBe('N/D')
  })
})
