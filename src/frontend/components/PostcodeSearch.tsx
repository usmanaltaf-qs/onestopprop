'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { Search, Loader2 } from 'lucide-react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { useSearchStore } from '@/stores/useSearchStore'
import { isValidUKPostcode, formatPostcode } from '@/lib/utils'

const postcodeSchema = z.object({
  postcode: z
    .string()
    .min(1, 'Please enter a postcode')
    .refine((val) => isValidUKPostcode(val), {
      message: 'Please enter a valid UK postcode',
    }),
})

type PostcodeFormData = z.infer<typeof postcodeSchema>

interface PostcodeSearchProps {
  variant?: 'hero' | 'compact'
  autoFocus?: boolean
  onSearchStart?: () => void
}

export function PostcodeSearch({
  variant = 'hero',
  autoFocus = false,
  onSearchStart,
}: PostcodeSearchProps) {
  const router = useRouter()
  const { startSearch, setSearchResult, setError, isSearching } = useSearchStore()
  const [localLoading, setLocalLoading] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
  } = useForm<PostcodeFormData>({
    resolver: zodResolver(postcodeSchema),
    defaultValues: {
      postcode: '',
    },
  })

  const onSubmit = async (data: PostcodeFormData) => {
    const formattedPostcode = formatPostcode(data.postcode)
    setValue('postcode', formattedPostcode)
    
    setLocalLoading(true)
    startSearch(formattedPostcode)
    onSearchStart?.()

    try {
      // Create SSE connection for streaming results
      const eventSource = new EventSource(
        `${process.env.NEXT_PUBLIC_API_URL}/api/search/stream?postcode=${encodeURIComponent(formattedPostcode)}`
      )

      eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data)
        
        if (data.type === 'progress') {
          useSearchStore.getState().updateProgress(data.payload)
        } else if (data.type === 'complete') {
          setSearchResult(data.payload)
          eventSource.close()
          setLocalLoading(false)
          router.push('/dashboard')
        } else if (data.type === 'error') {
          setError(data.payload.message)
          eventSource.close()
          setLocalLoading(false)
        }
      }

      eventSource.onerror = () => {
        setError('Failed to connect to search service')
        eventSource.close()
        setLocalLoading(false)
      }
    } catch (error) {
      setError('An unexpected error occurred')
      setLocalLoading(false)
    }
  }

  const isLoading = localLoading || isSearching

  if (variant === 'compact') {
    return (
      <form onSubmit={handleSubmit(onSubmit)} className="flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            {...register('postcode')}
            placeholder="Enter postcode"
            className="pl-9"
            autoFocus={autoFocus}
            disabled={isLoading}
          />
        </div>
        <Button type="submit" disabled={isLoading}>
          {isLoading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            'Search'
          )}
        </Button>
      </form>
    )
  }

  return (
    <motion.form
      onSubmit={handleSubmit(onSubmit)}
      className="w-full max-w-xl"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2 }}
    >
      <div className="flex flex-col gap-4 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute left-4 top-1/2 h-5 w-5 -translate-y-1/2 text-gray-400" />
          <Input
            {...register('postcode')}
            placeholder="Enter your postcode (e.g., SW1A 1AA)"
            className="h-14 pl-12 text-lg bg-white/10 border-white/20 text-white placeholder:text-gray-400 focus:bg-white/15 focus:border-white/40"
            autoFocus={autoFocus}
            disabled={isLoading}
          />
        </div>
        <Button
          type="submit"
          size="lg"
          className="h-14 px-8 text-lg bg-primary hover:bg-primary/90"
          disabled={isLoading}
        >
          {isLoading ? (
            <>
              <Loader2 className="mr-2 h-5 w-5 animate-spin" />
              Searching...
            </>
          ) : (
            'Find Deals'
          )}
        </Button>
      </div>
      {errors.postcode && (
        <motion.p
          className="mt-2 text-sm text-red-300"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          {errors.postcode.message}
        </motion.p>
      )}
    </motion.form>
  )
}
