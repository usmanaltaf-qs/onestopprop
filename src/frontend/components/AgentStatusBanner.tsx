'use client'

import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Check, Loader2, AlertCircle, Search } from 'lucide-react'
import { useSearchStore } from '@/stores/useSearchStore'
import { SearchProgress, ServiceCategory } from '@/types'
import { getCategoryName } from '@/lib/utils'

export function AgentStatusBanner() {
  const { isSearching, searchProgress, error } = useSearchStore()
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    if (isSearching || searchProgress.length > 0) {
      setIsVisible(true)
    }
  }, [isSearching, searchProgress])

  // Auto-hide after search completes
  useEffect(() => {
    const allComplete = searchProgress.every((p) => p.status === 'complete')
    if (allComplete && searchProgress.length > 0 && !isSearching) {
      const timer = setTimeout(() => {
        setIsVisible(false)
      }, 3000)
      return () => clearTimeout(timer)
    }
  }, [searchProgress, isSearching])

  if (!isVisible && !error) return null

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -20 }}
        className={`rounded-lg border p-4 mb-6 ${
          error
            ? 'bg-red-50 border-red-200'
            : 'bg-primary/5 border-primary/20'
        }`}
      >
        {error ? (
          <div className="flex items-center gap-3 text-red-800">
            <AlertCircle className="h-5 w-5" />
            <span>{error}</span>
          </div>
        ) : (
          <>
            <div className="flex items-center gap-2 mb-3">
              <Search className="h-5 w-5 text-primary animate-pulse" />
              <span className="font-medium text-primary">
                {isSearching ? 'Agent searching for deals...' : 'Search complete'}
              </span>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
              {searchProgress.map((progress) => (
                <ProgressItem key={progress.category} progress={progress} />
              ))}
            </div>
          </>
        )}
      </motion.div>
    </AnimatePresence>
  )
}

function ProgressItem({ progress }: { progress: SearchProgress }) {
  const StatusIcon = {
    pending: () => <div className="h-4 w-4 rounded-full bg-gray-200" />,
    searching: () => <Loader2 className="h-4 w-4 animate-spin text-primary" />,
    complete: () => <Check className="h-4 w-4 text-green-600" />,
    error: () => <AlertCircle className="h-4 w-4 text-red-600" />,
  }[progress.status]

  const statusText = {
    pending: 'Waiting...',
    searching: 'Searching...',
    complete: progress.resultsCount
      ? `${progress.resultsCount} deals found`
      : 'Done',
    error: progress.message || 'Error',
  }[progress.status]

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex items-center gap-2 text-sm"
    >
      <StatusIcon />
      <span className="font-medium">{getCategoryName(progress.category)}</span>
      <span className="text-muted-foreground">—</span>
      <span
        className={
          progress.status === 'error'
            ? 'text-red-600'
            : progress.status === 'complete'
            ? 'text-green-600'
            : 'text-muted-foreground'
        }
      >
        {statusText}
      </span>
    </motion.div>
  )
}
