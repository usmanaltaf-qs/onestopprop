import { type ClassValue, clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'
import { ContractStatus, ServiceCategory, ServiceCategoryInfo } from '@/types'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

// UK Postcode validation regex
export const UK_POSTCODE_REGEX = /^[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}$/i

export function isValidUKPostcode(postcode: string): boolean {
  return UK_POSTCODE_REGEX.test(postcode.trim())
}

export function formatPostcode(postcode: string): string {
  const cleaned = postcode.replace(/\s/g, '').toUpperCase()
  if (cleaned.length > 4) {
    return `${cleaned.slice(0, -3)} ${cleaned.slice(-3)}`
  }
  return cleaned
}

export function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency: 'GBP',
  }).format(amount)
}

export function formatDate(date: string | Date): string {
  return new Intl.DateTimeFormat('en-GB', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(new Date(date))
}

export function getDaysUntil(date: string | Date): number {
  const targetDate = new Date(date)
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  targetDate.setHours(0, 0, 0, 0)
  const diffTime = targetDate.getTime() - today.getTime()
  return Math.ceil(diffTime / (1000 * 60 * 60 * 24))
}

export function getContractStatus(endDate: string): ContractStatus {
  const daysUntil = getDaysUntil(endDate)
  if (daysUntil < 0) return 'expired'
  if (daysUntil <= 60) return 'expiring-soon'
  return 'active'
}

export function getStatusColor(status: ContractStatus): string {
  switch (status) {
    case 'active':
      return 'bg-status-active text-white'
    case 'expiring-soon':
      return 'bg-status-expiring text-white'
    case 'expired':
      return 'bg-status-expired text-white'
  }
}

export function getStatusLabel(status: ContractStatus): string {
  switch (status) {
    case 'active':
      return 'Active'
    case 'expiring-soon':
      return 'Expiring Soon'
    case 'expired':
      return 'Expired'
  }
}

// Service categories configuration
export const SERVICE_CATEGORIES: ServiceCategoryInfo[] = [
  {
    id: 'gas',
    name: 'Gas',
    icon: 'Flame',
    description: 'Compare gas suppliers and tariffs',
  },
  {
    id: 'electricity',
    name: 'Electricity',
    icon: 'Zap',
    description: 'Find the best electricity deals',
  },
  {
    id: 'broadband',
    name: 'Broadband',
    icon: 'Wifi',
    description: 'Compare broadband speeds and prices',
  },
  {
    id: 'mortgage',
    name: 'Mortgage',
    icon: 'Home',
    description: 'Explore mortgage rates and options',
  },
  {
    id: 'home-insurance',
    name: 'Home Insurance',
    icon: 'Shield',
    description: 'Protect your home and contents',
  },
  {
    id: 'water',
    name: 'Water',
    icon: 'Droplets',
    description: 'Water supplier information',
  },
  {
    id: 'council-tax',
    name: 'Council Tax',
    icon: 'Building2',
    description: 'Council tax band and payments',
  },
  {
    id: 'boiler-cover',
    name: 'Boiler Cover',
    icon: 'Wrench',
    description: 'Boiler and heating cover plans',
  },
  {
    id: 'removals',
    name: 'Removals',
    icon: 'Truck',
    description: 'Moving and removal services',
  },
]

export function getCategoryInfo(category: ServiceCategory | string): ServiceCategoryInfo | undefined {
  return SERVICE_CATEGORIES.find((c) => c.id === category)
}

export function getCategoryName(category: ServiceCategory | string): string {
  return getCategoryInfo(category)?.name || String(category).replace(/-|_/g, ' ')
}

// Debounce utility
export function debounce<T extends (...args: Parameters<T>) => void>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: NodeJS.Timeout | null = null
  return (...args: Parameters<T>) => {
    if (timeout) clearTimeout(timeout)
    timeout = setTimeout(() => func(...args), wait)
  }
}

// Generate random ID
export function generateId(): string {
  return Math.random().toString(36).substring(2, 15)
}
