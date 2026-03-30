'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useParams, useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { ArrowLeft, Filter } from 'lucide-react'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { ProviderCard, ProviderCardSkeleton } from '@/components/ProviderCard'
import { useToast } from '@/components/ui/use-toast'
import { api } from '@/lib/api'
import { useSearchStore } from '@/stores/useSearchStore'
import { getCategoryName, getCategoryInfo } from '@/lib/utils'
import { ProviderResult, ServiceCategory } from '@/types'

type SortOption = 'price-asc' | 'price-desc' | 'rating' | 'best-deal'

export default function ServiceDetailPage() {
  const params = useParams()
  const router = useRouter()
  const queryClient = useQueryClient()
  const { toast } = useToast()
  const { postcode } = useSearchStore()
  
  const category = params.category as ServiceCategory
  const categoryInfo = getCategoryInfo(category)

  const [sortBy, setSortBy] = useState<SortOption>('best-deal')
  const [selectedProviderId, setSelectedProviderId] = useState<string | null>(null)

  const { data: providers, isLoading } = useQuery({
    queryKey: ['providers', category, postcode],
    queryFn: async () => {
      if (!postcode) return []
      const response = await api.getProviders(category, postcode)
      return response.data || []
    },
    enabled: !!postcode,
  })

  const selectMutation = useMutation({
    mutationFn: async (provider: ProviderResult) => {
      return api.selectProvider(provider.id, category)
    },
    onSuccess: () => {
      toast({
        title: 'Contract added!',
        description: 'Your new contract has been saved to your dashboard.',
        variant: 'default',
      })
      queryClient.invalidateQueries({ queryKey: ['contracts'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard-summary'] })
      router.push('/dashboard')
    },
    onError: (error) => {
      toast({
        title: 'Error',
        description: 'Failed to save contract. Please try again.',
        variant: 'destructive',
      })
    },
  })

  const handleSelectProvider = (provider: ProviderResult) => {
    setSelectedProviderId(provider.id)
    selectMutation.mutate(provider)
  }

  // Sort providers
  const sortedProviders = providers ? [...providers].sort((a, b) => {
    switch (sortBy) {
      case 'price-asc':
        return a.monthlyPrice - b.monthlyPrice
      case 'price-desc':
        return b.monthlyPrice - a.monthlyPrice
      case 'rating':
        return b.rating - a.rating
      case 'best-deal':
      default:
        // Best deal considers price and rating
        const scoreA = (5 - a.rating) + (a.monthlyPrice / 10)
        const scoreB = (5 - b.rating) + (b.monthlyPrice / 10)
        return scoreA - scoreB
    }
  }) : []

  // Mark best deal
  const providersWithBadge = sortedProviders.map((provider, index) => ({
    ...provider,
    isBestDeal: index === 0 && sortBy === 'best-deal',
  }))

  if (!postcode) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Link href="/dashboard">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <h1 className="text-2xl font-serif">{getCategoryName(category)}</h1>
        </div>

        <Card>
          <CardContent className="p-12 text-center">
            <p className="text-muted-foreground mb-4">
              Please enter your postcode first to see available deals.
            </p>
            <Link href="/dashboard">
              <Button>Go to Dashboard</Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <Link href="/dashboard">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <div>
            <h1 className="text-2xl font-serif">{getCategoryName(category)} Deals</h1>
            <p className="text-muted-foreground text-sm">
              Showing deals for {postcode}
            </p>
          </div>
        </div>

        {/* Sort */}
        <div className="flex items-center gap-2">
          <Filter className="h-4 w-4 text-muted-foreground" />
          <Select value={sortBy} onValueChange={(val) => setSortBy(val as SortOption)}>
            <SelectTrigger className="w-[180px]">
              <SelectValue placeholder="Sort by" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="best-deal">Best Deal</SelectItem>
              <SelectItem value="price-asc">Price: Low to High</SelectItem>
              <SelectItem value="price-desc">Price: High to Low</SelectItem>
              <SelectItem value="rating">Highest Rated</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Category Info */}
      {categoryInfo && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <Card className="bg-primary/5 border-primary/20">
            <CardContent className="p-4">
              <p className="text-sm">{categoryInfo.description}</p>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Provider List */}
      <div className="space-y-4">
        {isLoading ? (
          <>
            {[...Array(3)].map((_, i) => (
              <ProviderCardSkeleton key={i} />
            ))}
          </>
        ) : providersWithBadge.length > 0 ? (
          providersWithBadge.map((provider, index) => (
            <ProviderCard
              key={provider.id}
              provider={provider}
              onSelect={handleSelectProvider}
              isSelected={selectedProviderId === provider.id}
              showBadge={provider.isBestDeal}
              index={index}
            />
          ))
        ) : (
          <Card>
            <CardContent className="p-12 text-center">
              <p className="text-muted-foreground">
                No deals found for this service in your area. Try a different postcode.
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}
