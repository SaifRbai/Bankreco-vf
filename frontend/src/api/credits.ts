import apiClient from './client'

export interface Sector {
  id: number
  name: Record<string, string> | string
  description: Record<string, string> | string
}

export interface CreditOffer {
  id: number
  title: Record<string, string> | string
  description: Record<string, string> | string
  min_amount: number
  max_amount: number
  min_duration_months: number
  max_duration_months: number
  interest_rate: number
  target_need: string
  min_company_age_years: number
  sectors: Sector[]
  created_at: string
  score: number
  missing_reasons: string[]
  badge_label: string
  compatibility_reason: string
}

export interface CompanyProfile {
  sector_id: number | null
  sector_name: string | null
  company_age_years: number | null
  annual_revenue: number | null
  employee_count: number | null
  primary_need: string | null
}

export interface SimulationResult {
  monthly_payment: number
  total_cost: number
  total_interest: number
}

export interface CreditApplication {
  id: number
  offer: number
  offer_title: string
  requested_amount: number
  requested_duration_months: number
  message: string
  status: 'pending' | 'approved' | 'rejected'
  created_at: string
}

export interface RecommendedResponse {
  recommendation_mode: 'rules' | 'ml'
  offers: CreditOffer[]
}

export const creditsApi = {
  getSectors: () => apiClient.get<Sector[]>('/api/sectors/'),
  getCompanyProfile: () => apiClient.get<CompanyProfile>('/api/credits/company-profile/'),
  updateCompanyProfile: (data: Partial<CompanyProfile>) =>
    apiClient.patch<CompanyProfile>('/api/credits/company-profile/', data),
  getRecommended: () => apiClient.get<RecommendedResponse>('/api/credit-offers/recommended'),
  simulate: (id: number, amount: number, duration: number) =>
    apiClient.get<SimulationResult>(`/api/credit-offers/${id}/simulate`, {
      params: { amount, duration },
    }),
  apply: (id: number, data: { requested_amount: number; requested_duration_months: number; message?: string }) =>
    apiClient.post<CreditApplication>(`/api/credit-offers/${id}/apply`, data),
}
