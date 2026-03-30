'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { motion } from 'framer-motion'
import {
  ArrowLeft,
  Loader2,
  ExternalLink,
  Star,
  Check,
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { useSearchStore } from '@/stores/useSearchStore'
import { SERVICE_CATEGORIES } from '@/lib/utils'

interface Provider {
  provider_name: string
  logo_url: string | null
  product_name: string
  monthly_cost_gbp: number
  annual_cost_gbp: number
  features: string[]
  url: string
  best_deal: boolean
  extra?: Record<string, any>
}

interface SearchResults {
  [category: string]: Provider[]
}

export default function ResultsPage() {
  const router = useRouter()
  const { postcode, searchResult, isSearching, error } = useSearchStore()
  const [selectedCategory, setSelectedCategory] = useState<string>('gas')

  useEffect(() => {
    // If no search results and not searching, redirect to home
    if (!searchResult && !isSearching && !postcode) {
      router.push('/')
    }
  }, [searchResult, isSearching, postcode, router])

  if (isSearching) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="h-12 w-12 animate-spin text-primary mx-auto mb-4" />
          <h2 className="text-xl font-semibold">Searching for the best deals...</h2>
          <p className="text-muted-foreground mt-2">This may take a few seconds</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-red-600">Search Failed</h2>
          <p className="text-muted-foreground mt-2">{error}</p>
          <Button onClick={() => router.push('/')} className="mt-4">
            Try Again
          </Button>
        </div>
      </div>
    )
  }

  if (!searchResult) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    )
  }

  const results = searchResult as unknown as SearchResults
  const categories = Object.keys(results).filter(cat => results[cat] && results[cat].length > 0)
  const selectedProviders = results[selectedCategory] || []

  // Calculate total potential savings
  const calculateSavings = () => {
    let totalCurrent = 0
    let totalBest = 0
    categories.forEach(cat => {
      const providers = results[cat] || []
      if (providers.length > 0) {
        const cheapest = Math.min(...providers.map(p => p.monthly_cost_gbp))
        const average = providers.reduce((sum, p) => sum + p.monthly_cost_gbp, 0) / providers.length
        totalCurrent += average
        totalBest += cheapest
      }
    })
    return Math.round((totalCurrent - totalBest) * 12)
  }

  const potentialSavings = calculateSavings()

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-hero text-white py-8">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between mb-4">
            <Link href="/" className="flex items-center text-white/80 hover:text-white">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to search
            </Link>
            <Link href="/register">
              <Button variant="secondary" size="sm">
                Create Account to Save Results
              </Button>
            </Link>
          </div>
          <h1 className="text-2xl md:text-3xl font-serif mb-2">
            Results for {postcode}
          </h1>
          <p className="text-white/80">
            We found {categories.length} service categories with deals for you
          </p>
          {potentialSavings > 0 && (
            <div className="mt-4 bg-white/10 rounded-lg p-4 inline-block">
              <p className="text-sm text-white/80">Potential Annual Savings</p>
              <p className="text-2xl font-bold">£{potentialSavings}</p>
            </div>
          )}
        </div>
      </div>

      <div className="container mx-auto px-4 py-8">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Category Sidebar */}
          <div className="lg:w-64 flex-shrink-0">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Categories</CardTitle>
              </CardHeader>
              <CardContent className="p-2">
                <div className="space-y-1">
                  {categories.map((category) => {
                    const catInfo = SERVICE_CATEGORIES.find(c => c.id === category)
                    const providers = results[category] || []
                    const bestDeal = providers.find(p => p.best_deal)
                    
                    return (
                      <button
                        key={category}
                        onClick={() => setSelectedCategory(category)}
                        className={`w-full text-left px-3 py-2 rounded-lg transition-colors ${
                          selectedCategory === category
                            ? 'bg-primary text-white'
                            : 'hover:bg-gray-100'
                        }`}
                      >
                        <div className="font-medium capitalize">
                          {catInfo?.name || category.replace('_', ' ')}
                        </div>
                        <div className={`text-sm ${selectedCategory === category ? 'text-white/80' : 'text-muted-foreground'}`}>
                          {providers.length} deals
                          {bestDeal && ` • From £${bestDeal.monthly_cost_gbp.toFixed(2)}/mo`}
                        </div>
                      </button>
                    )
                  })}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Results */}
          <div className="flex-1">
            <div className="mb-4">
              <h2 className="text-xl font-semibold capitalize">
                {SERVICE_CATEGORIES.find(c => c.id === selectedCategory)?.name || selectedCategory.replace('_', ' ')} Deals
              </h2>
              <p className="text-muted-foreground">
                {selectedProviders.length} providers found
              </p>
            </div>

            <div className="space-y-4">
              {selectedProviders.map((provider, index) => (
                <motion.div
                  key={`${provider.provider_name}-${index}`}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  <Card className={provider.best_deal ? 'ring-2 ring-primary' : ''}>
                    <CardContent className="p-6">
                      <div className="flex flex-col md:flex-row md:items-center gap-4">
                        {/* Logo */}
                        <div className="flex-shrink-0">
                          {provider.logo_url ? (
                            <img
                              src={provider.logo_url}
                              alt={provider.provider_name}
                              className="h-12 w-24 object-contain"
                            />
                          ) : (
                            <div className="h-12 w-24 bg-gray-100 rounded flex items-center justify-center text-sm font-medium">
                              {provider.provider_name}
                            </div>
                          )}
                        </div>

                        {/* Details */}
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <h3 className="font-semibold">{provider.provider_name}</h3>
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
                              <span key={i} className="inline-flex items-center text-xs text-muted-foreground">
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
                          <div className="text-2xl font-bold text-primary">
                            £{provider.monthly_cost_gbp.toFixed(2)}
                          </div>
                          <div className="text-sm text-muted-foreground mb-3">
                            per month
                          </div>
                          <a href={provider.url} target="_blank" rel="noopener noreferrer">
                            <Button size="sm" className="w-full">
                              View Deal
                              <ExternalLink className="h-3 w-3 ml-2" />
                            </Button>
                          </a>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
