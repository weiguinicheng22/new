import { describe, it, expect } from 'vitest'
import { formatDate } from '../date'

describe('formatDate', () => {
  it('should format date with default pattern', () => {
    const date = new Date('2026-05-13T10:30:00')
    const result = formatDate(date)
    expect(result).toBe('2026-05-13 10:30:00')
  })

  it('should format date with custom pattern YYYY-MM-DD', () => {
    const date = new Date('2026-05-13T10:30:00')
    const result = formatDate(date, 'YYYY-MM-DD')
    expect(result).toBe('2026-05-13')
  })

  it('should format date with year-month only', () => {
    const date = new Date('2026-05-13T10:30:00')
    const result = formatDate(date, 'YYYY-MM')
    expect(result).toBe('2026-05')
  })

  it('should handle timestamps', () => {
    const result = formatDate(new Date(2026, 4, 13), 'YYYY-MM-DD')
    expect(result).toBe('2026-05-13')
  })

  it('should format with full date-time pattern', () => {
    const date = new Date('2026-01-05T03:08:09')
    const result = formatDate(date, 'YYYY-MM-DD HH:mm:ss')
    expect(result).toBe('2026-01-05 03:08:09')
  })
})
