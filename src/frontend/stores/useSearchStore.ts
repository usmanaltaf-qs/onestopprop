import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { SearchProgress, SearchResult, ServiceCategory } from '@/types'

interface SearchState {
  // Current search
  postcode: string | null
  isSearching: boolean
  searchResult: SearchResult | null
  searchProgress: SearchProgress[]
  error: string | null

  // Actions
  setPostcode: (postcode: string | null) => void
  startSearch: (postcode: string) => void
  updateProgress: (progress: SearchProgress) => void
  setSearchResult: (result: SearchResult) => void
  setError: (error: string | null) => void
  clearSearch: () => void
}

export const useSearchStore = create<SearchState>()(
  persist(
    (set, get) => ({
      // Initial state
      postcode: null,
      isSearching: false,
      searchResult: null,
      searchProgress: [],
      error: null,

      // Actions
      setPostcode: (postcode) => set({ postcode }),

      startSearch: (postcode) => {
        const initialProgress: SearchProgress[] = [
          { category: 'gas', status: 'pending' },
          { category: 'electricity', status: 'pending' },
          { category: 'broadband', status: 'pending' },
          { category: 'mortgage', status: 'pending' },
          { category: 'home-insurance', status: 'pending' },
          { category: 'water', status: 'pending' },
          { category: 'council-tax', status: 'pending' },
          { category: 'boiler-cover', status: 'pending' },
          { category: 'removals', status: 'pending' },
        ]

        set({
          postcode,
          isSearching: true,
          searchResult: null,
          searchProgress: initialProgress,
          error: null,
        })
      },

      updateProgress: (progress) => {
        const currentProgress = get().searchProgress
        const updatedProgress = currentProgress.map((p) =>
          p.category === progress.category ? progress : p
        )
        set({ searchProgress: updatedProgress })
      },

      setSearchResult: (result) => set({ 
        searchResult: result, 
        isSearching: false 
      }),

      setError: (error) => set({ 
        error, 
        isSearching: false 
      }),

      clearSearch: () =>
        set({
          postcode: null,
          isSearching: false,
          searchResult: null,
          searchProgress: [],
          error: null,
        }),
    }),
    {
      name: 'onestopprop-search',
      partialize: (state) => ({
        postcode: state.postcode,
        searchResult: state.searchResult,
      }),
    }
  )
)
