'use client'

import { useState, useEffect } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { ArrowLeft, Filter, Loader2, Bot, Sparkles, ExternalLink, Check, Star } from 'lucide-react'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { useToast } from '@/components/ui/use-toast'
import { useSearchStore } from '@/stores/useSearchStore'
import { getCategoryName, getCategoryInfo } from '@/lib/utils'
import { ServiceCategory } from '@/types'

// Backend provider result type
interface BackendProvider {
  provider_name: string
  logo_url: string | null
  product_name: string
  monthly_cost_gbp: number
  annual_cost_gbp: number
  features: string[]
  url: string
  best_deal: boolean
  extra?: Record<string, any>
  source?: string
  is_live_link?: boolean
  fetched_at?: string
}

type SortOption = 'price-asc' | 'price-desc' | 'best-deal'

export default function ServiceDetailPage() {
  const params = useParams()
  const router = useRouter()
  const { toast } = useToast()
  const { postcode } = useSearchStore()
  
  const category = params.category as string
  const categoryInfo = getCategoryInfo(category as ServiceCategory)

  const [sortBy, setSortBy] = useState<SortOption>('best-deal')
  const [providers, setProviders] = useState<BackendProvider[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [agentStatus, setAgentStatus] = useState<string>('Initializing AI agent...')

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

  // Convert URL slug (hyphens) to backend format (underscores)
  const backendCategory = category.replace(/-/g, '_')

  useEffect(() => {
    if (!postcode) {
      setIsLoading(false)
      return
    }

    const fetchProviders = async () => {
      setIsLoading(true)
      setAgentStatus('🔍 AI Agent scanning comparison websites...')

      try {
        // Simulate agent thinking stages
        await new Promise(r => setTimeout(r, 500))
        setAgentStatus('🌐 Checking provider APIs and deals...')

        const response = await fetch(
          `${API_URL}/api/search/providers/${backendCategory}?postcode=${encodeURIComponent(postcode)}`,
          { credentials: 'include' }
        )

        await new Promise(r => setTimeout(r, 300))
        setAgentStatus('📊 Analyzing prices and features...')

        if (!response.ok) {
          throw new Error('Failed to fetch providers')
        }

        const data = await response.json()
        
        await new Promise(r => setTimeout(r, 200))
        setAgentStatus('✨ Found the best deals for you!')

        setProviders(data || [])
      } catch (error) {
        console.error('Error fetching providers:', error)
        toast({
          title: 'Error',
          description: 'Failed to fetch providers. Please try again.',
          variant: 'destructive',
        })
        setProviders([])
      } finally {
        setIsLoading(false)
      }
    }

    fetchProviders()
  }, [backendCategory, postcode, API_URL, toast])

  // Sort providers
  const sortedProviders = [...providers].sort((a, b) => {
    switch (sortBy) {
      case 'price-asc':
        return a.monthly_cost_gbp - b.monthly_cost_gbp
      case 'price-desc':
        return b.monthly_cost_gbp - a.monthly_cost_gbp
      case 'best-deal':
      default:
        // Best deals first, then by price
        if (a.best_deal && !b.best_deal) return -1
        if (!a.best_deal && b.best_deal) return 1
        return a.monthly_cost_gbp - b.monthly_cost_gbp
    }
  })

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
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* AI Agent Status Banner */}
      {isLoading && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <Card className="bg-gradient-to-r from-purple-500/10 to-blue-500/10 border-purple-500/20">
            <CardContent className="p-4 flex items-center gap-4">
              <div className="h-10 w-10 rounded-full bg-purple-500/20 flex items-center justify-center">
                <Bot className="h-5 w-5 text-purple-600 animate-pulse" />
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-purple-600" />
                  <span className="font-medium text-purple-900">AI Agent Working</span>
                </div>
                <p className="text-sm text-purple-700">{agentStatus}</p>
              </div>
              <Loader2 className="h-5 w-5 animate-spin text-purple-600" />
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Category Info */}
      {categoryInfo && !isLoading && (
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
              <Card key={i} className="animate-pulse">
                <CardContent className="p-6">
                  <div className="flex items-center gap-4">
                    <div className="h-12 w-24 bg-gray-200 rounded" />
                    <div className="flex-1 space-y-2">
                      <div className="h-4 bg-gray-200 rounded w-1/3" />
                      <div className="h-3 bg-gray-200 rounded w-1/2" />
                    </div>
                    <div className="text-right space-y-2">
                      <div className="h-6 bg-gray-200 rounded w-20" />
                      <div className="h-8 bg-gray-200 rounded w-24" />
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </>
        ) : sortedProviders.length > 0 ? (
          sortedProviders.map((provider, index) => (
            <motion.div
              key={`${provider.provider_name}-${index}`}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
            >
              <Card className={provider.best_deal ? 'ring-2 ring-primary shadow-lg' : 'hover:shadow-md transition-shadow'}>
                <CardContent className="p-6">
                  <div className="flex flex-col md:flex-row md:items-center gap-4">
                    {/* Provider Logo */}
                    <div className="flex-shrink-0 h-14 w-28 bg-white border rounded-lg flex items-center justify-center p-2">
                      {provider.logo_url ? (
                        <img
                          src={provider.logo_url}
                          alt={`${provider.provider_name} logo`}
                          className="h-full w-full object-contain"
                          onError={(e) => {
                            // Hide broken image and show text fallback
                            e.currentTarget.style.display = 'none';
                            e.currentTarget.nextElementSibling?.classList.remove('hidden');
                          }}
                        />
                      ) : null}
                      <span className={`text-sm font-semibold text-gray-700 text-center ${provider.logo_url ? 'hidden' : ''}`}>
                        {provider.provider_name}
                      </span>
                    </div>

                    {/* Details */}
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <h3 className="font-semibold text-lg">{provider.provider_name}</h3>
                        {provider.best_deal && (
                          <Badge className="bg-primary">
                            <Star className="h-3 w-3 mr-1" />
                            Best Deal
                          </Badge>
                        )}
                      </div>
                      <p className="text-muted-foreground text-sm mb-2">
                        {provider.product_name}
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {provider.features.slice(0, 3).map((feature, i) => (
                          <span key={i} className="inline-flex items-center text-xs text-muted-foreground bg-gray-100 px-2 py-1 rounded">
                            <Check className="h-3 w-3 mr-1 text-green-500" />
                            {feature}
                          </span>
                        ))}
                      </div>
                      {provider.extra && (
                        <div className="flex flex-wrap gap-3 mt-2 text-xs text-muted-foreground">
                          {Object.entries(provider.extra).slice(0, 4).map(([key, value]) => (
                            <span key={key}>
                              {key.replace(/_/g, ' ')}: <strong>{String(value)}</strong>
                            </span>
                          ))}
                        </div>
                      )}
                    </div>

                    {/* Price & CTA */}
                    <div className="text-right">
                      {provider.monthly_cost_gbp > 0 ? (
                        <>
                          <div className="text-2xl font-bold text-primary">
                            £{provider.monthly_cost_gbp.toFixed(2)}
                          </div>
                          <div className="text-sm text-muted-foreground mb-3">
                            per month
                          </div>
                        </>
                      ) : (
                        <div className="text-sm text-muted-foreground mb-3">
                          <span className="text-primary font-medium">Live pricing</span>
                          <br />
                          Click to see quote
                        </div>
                      )}
                      <a href={provider.url} target="_blank" rel="noopener noreferrer">
                        <Button size="sm" className="w-full">
                          {provider.is_live_link ? 'Get Quote' : 'View Deal'}
                          <ExternalLink className="h-3 w-3 ml-2" />
                        </Button>
                      </a>
                      {provider.source && (
                        <p className="text-xs text-muted-foreground mt-1">
                          via {provider.source}
                        </p>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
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
