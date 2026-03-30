import { 
  ApiResponse, 
  Contract, 
  DashboardSummary, 
  ProviderResult, 
  RegisterInput, 
  Reminder, 
  SearchResult, 
  SentReminder,
  ServiceCategory 
} from '@/types'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class ApiClient {
  private baseUrl: string

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl
  }

  private async fetch<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    try {
      const response = await fetch(`${this.baseUrl}${endpoint}`, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        credentials: 'include',
      })

      const data = await response.json()

      if (!response.ok) {
        return {
          success: false,
          error: data.message || data.error || 'An error occurred',
        }
      }

      return {
        success: true,
        data,
      }
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Network error',
      }
    }
  }

  // Auth endpoints
  async register(input: RegisterInput): Promise<ApiResponse<{ userId: string }>> {
    return this.fetch('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(input),
    })
  }

  // Search endpoints
  async search(postcode: string): Promise<ApiResponse<SearchResult>> {
    return this.fetch('/api/search', {
      method: 'POST',
      body: JSON.stringify({ postcode }),
    })
  }

  createSearchStream(postcode: string): EventSource {
    return new EventSource(
      `${this.baseUrl}/api/search/stream?postcode=${encodeURIComponent(postcode)}`
    )
  }

  // Provider endpoints
  async getProviders(category: ServiceCategory, postcode: string): Promise<ApiResponse<ProviderResult[]>> {
    return this.fetch(`/api/search/providers/${category}?postcode=${encodeURIComponent(postcode)}`)
  }

  async selectProvider(
    providerId: string,
    category: ServiceCategory
  ): Promise<ApiResponse<Contract>> {
    return this.fetch('/api/contracts', {
      method: 'POST',
      body: JSON.stringify({ providerId, category }),
    })
  }

  // Contract endpoints
  async getContracts(): Promise<ApiResponse<Contract[]>> {
    return this.fetch('/api/contracts')
  }

  async getContract(id: string): Promise<ApiResponse<Contract>> {
    return this.fetch(`/api/contracts/${id}`)
  }

  async deleteContract(id: string): Promise<ApiResponse<void>> {
    return this.fetch(`/api/contracts/${id}`, {
      method: 'DELETE',
    })
  }

  // Dashboard endpoints
  async getDashboardSummary(): Promise<ApiResponse<DashboardSummary>> {
    return this.fetch('/api/dashboard/summary')
  }

  // Reminder endpoints
  async getReminders(): Promise<ApiResponse<Reminder[]>> {
    return this.fetch('/api/reminders')
  }

  async updateReminder(
    contractId: string,
    data: { enabled?: boolean; leadDays?: number }
  ): Promise<ApiResponse<Reminder>> {
    return this.fetch(`/api/reminders/${contractId}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    })
  }

  async getSentReminders(): Promise<ApiResponse<SentReminder[]>> {
    return this.fetch('/api/reminders/sent')
  }

  async resendVerificationEmail(): Promise<ApiResponse<void>> {
    return this.fetch('/api/auth/resend-verification', {
      method: 'POST',
    })
  }
}

export const api = new ApiClient(API_URL)
