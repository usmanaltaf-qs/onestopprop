// Service Categories
export type ServiceCategory =
  | 'gas'
  | 'electricity'
  | 'broadband'
  | 'mortgage'
  | 'home-insurance'
  | 'water'
  | 'council-tax'
  | 'boiler-cover'
  | 'removals'

export interface ServiceCategoryInfo {
  id: ServiceCategory
  name: string
  icon: string
  description: string
}

// Provider Types
export interface ProviderResult {
  id: string
  name: string
  logo: string
  category: ServiceCategory
  monthlyPrice: number
  annualPrice?: number
  contractLength: number // in months
  rating: number // 0-5
  reviewCount: number
  specs: ProviderSpecs
  features: string[]
  isBestDeal?: boolean
}

export interface ProviderSpecs {
  // Broadband
  downloadSpeed?: number
  uploadSpeed?: number
  dataLimit?: string
  // Energy (Gas/Electricity)
  unitRate?: number
  standingCharge?: number
  greenEnergy?: boolean
  fixedRate?: boolean
  // Mortgage
  interestRate?: number
  mortgageType?: 'fixed' | 'variable' | 'tracker'
  ltv?: number
  // Insurance
  excessAmount?: number
  coverLevel?: string
  // Generic
  [key: string]: unknown
}

// Contract Types
export interface Contract {
  id: string
  userId: string
  providerId: string
  providerName: string
  providerLogo: string
  category: ServiceCategory
  monthlyPrice: number
  startDate: string
  endDate: string
  status: ContractStatus
  reminderEnabled: boolean
  reminderLeadDays: number
}

export type ContractStatus = 'active' | 'expiring-soon' | 'expired'

// Search Types
export interface SearchResult {
  postcode: string
  timestamp: string
  categories: {
    [key in ServiceCategory]?: ProviderResult[]
  }
}

export interface SearchProgress {
  category: ServiceCategory
  status: 'pending' | 'searching' | 'complete' | 'error'
  message?: string
  resultsCount?: number
}

// Reminder Types
export interface Reminder {
  id: string
  contractId: string
  category: ServiceCategory
  providerName: string
  enabled: boolean
  leadDays: number
  lastSentAt?: string
  nextSendAt?: string
}

export interface SentReminder {
  id: string
  contractId: string
  serviceName: string
  sentAt: string
  providerMentioned: string
  actionTaken?: 'switched' | 'renewed' | 'dismissed' | null
}

// User Types
export interface User {
  id: string
  email: string
  name: string
  postcode?: string
  createdAt: string
}

// API Response Types
export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  message?: string
}

// Dashboard Summary
export interface DashboardSummary {
  totalMonthlySpend: number
  potentialSavings: number
  activeContracts: number
  expiringContracts: number
  contractsByCategory: {
    category: ServiceCategory
    count: number
    totalSpend: number
  }[]
}

// Auth Types
export interface RegisterInput {
  email: string
  password: string
  name: string
}

export interface LoginInput {
  email: string
  password: string
}
