'use client'

import { motion } from 'framer-motion'
import Image from 'next/image'
import { Star, Check, Sparkles } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ProviderResult } from '@/types'
import { formatCurrency, getCategoryName } from '@/lib/utils'

interface ProviderCardProps {
  provider: ProviderResult
  onSelect: (provider: ProviderResult) => void
  isSelected?: boolean
  showBadge?: boolean
  index?: number
}

export function ProviderCard({
  provider,
  onSelect,
  isSelected = false,
  showBadge = false,
  index = 0,
}: ProviderCardProps) {
  const renderSpecs = () => {
    const specs = provider.specs
    const category = provider.category

    switch (category) {
      case 'broadband':
        return (
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Download</span>
              <p className="font-semibold">{specs.downloadSpeed} Mbps</p>
            </div>
            <div>
              <span className="text-muted-foreground">Upload</span>
              <p className="font-semibold">{specs.uploadSpeed} Mbps</p>
            </div>
            {specs.dataLimit && (
              <div className="col-span-2">
                <span className="text-muted-foreground">Data</span>
                <p className="font-semibold">{specs.dataLimit}</p>
              </div>
            )}
          </div>
        )
      case 'gas':
      case 'electricity':
        return (
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Unit Rate</span>
              <p className="font-semibold">{specs.unitRate}p/kWh</p>
            </div>
            <div>
              <span className="text-muted-foreground">Standing Charge</span>
              <p className="font-semibold">{specs.standingCharge}p/day</p>
            </div>
            {specs.greenEnergy && (
              <div className="col-span-2">
                <Badge variant="success" className="text-xs">
                  🌱 100% Green Energy
                </Badge>
              </div>
            )}
            {specs.fixedRate && (
              <Badge variant="outline" className="text-xs w-fit">
                Fixed Rate
              </Badge>
            )}
          </div>
        )
      case 'mortgage':
        return (
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Interest Rate</span>
              <p className="font-semibold">{specs.interestRate}%</p>
            </div>
            <div>
              <span className="text-muted-foreground">Type</span>
              <p className="font-semibold capitalize">{specs.mortgageType}</p>
            </div>
            {specs.ltv && (
              <div>
                <span className="text-muted-foreground">LTV</span>
                <p className="font-semibold">{specs.ltv}%</p>
              </div>
            )}
          </div>
        )
      case 'home-insurance':
        return (
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Excess</span>
              <p className="font-semibold">{formatCurrency(specs.excessAmount || 0)}</p>
            </div>
            {specs.coverLevel && (
              <div>
                <span className="text-muted-foreground">Cover Level</span>
                <p className="font-semibold">{specs.coverLevel}</p>
              </div>
            )}
          </div>
        )
      default:
        return null
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      whileHover={{ y: -4, transition: { duration: 0.2 } }}
    >
      <Card
        className={`relative overflow-hidden transition-all ${
          showBadge
            ? 'border-t-4 border-t-primary shadow-lg'
            : 'hover:shadow-md'
        } ${isSelected ? 'ring-2 ring-primary' : ''}`}
      >
        {showBadge && (
          <div className="absolute top-4 right-4">
            <Badge className="bg-primary text-white pulse-badge">
              <Sparkles className="mr-1 h-3 w-3" />
              Best Deal
            </Badge>
          </div>
        )}

        <CardContent className="p-6">
          <div className="flex items-start gap-4">
            {/* Provider Logo */}
            <div className="relative h-16 w-16 flex-shrink-0 rounded-lg bg-gray-100 p-2">
              <Image
                src={provider.logo || '/placeholder-logo.png'}
                alt={`${provider.name} logo`}
                fill
                className="object-contain p-1"
              />
            </div>

            {/* Provider Info */}
            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="font-semibold text-lg">{provider.name}</h3>
                  <p className="text-sm text-muted-foreground">
                    {getCategoryName(provider.category)}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-2xl font-bold text-primary">
                    {formatCurrency(provider.monthlyPrice)}
                  </p>
                  <p className="text-xs text-muted-foreground">/month</p>
                </div>
              </div>

              {/* Rating */}
              <div className="mt-2 flex items-center gap-2">
                <div className="flex items-center">
                  {[...Array(5)].map((_, i) => (
                    <Star
                      key={i}
                      className={`h-4 w-4 ${
                        i < Math.floor(provider.rating)
                          ? 'fill-yellow-400 text-yellow-400'
                          : 'fill-gray-200 text-gray-200'
                      }`}
                    />
                  ))}
                </div>
                <span className="text-sm text-muted-foreground">
                  ({provider.reviewCount} reviews)
                </span>
              </div>

              {/* Contract Length */}
              <p className="mt-1 text-sm text-muted-foreground">
                {provider.contractLength} month contract
              </p>
            </div>
          </div>

          {/* Specs */}
          <div className="mt-4 pt-4 border-t">{renderSpecs()}</div>

          {/* Features */}
          {provider.features.length > 0 && (
            <div className="mt-4 pt-4 border-t">
              <ul className="space-y-1">
                {provider.features.slice(0, 3).map((feature, i) => (
                  <li key={i} className="flex items-center gap-2 text-sm">
                    <Check className="h-4 w-4 text-primary" />
                    {feature}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Select Button */}
          <div className="mt-6">
            <Button
              className="w-full"
              onClick={() => onSelect(provider)}
              variant={isSelected ? 'secondary' : 'default'}
            >
              {isSelected ? 'Selected' : 'Select This Deal'}
            </Button>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

// Skeleton loader for ProviderCard
export function ProviderCardSkeleton() {
  return (
    <Card className="overflow-hidden">
      <CardContent className="p-6">
        <div className="flex items-start gap-4">
          <div className="h-16 w-16 rounded-lg bg-muted animate-pulse" />
          <div className="flex-1 space-y-2">
            <div className="h-5 w-32 bg-muted rounded animate-pulse" />
            <div className="h-4 w-24 bg-muted rounded animate-pulse" />
            <div className="h-4 w-20 bg-muted rounded animate-pulse" />
          </div>
          <div className="text-right space-y-1">
            <div className="h-8 w-20 bg-muted rounded animate-pulse" />
            <div className="h-3 w-12 bg-muted rounded animate-pulse" />
          </div>
        </div>
        <div className="mt-4 pt-4 border-t">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1">
              <div className="h-3 w-16 bg-muted rounded animate-pulse" />
              <div className="h-5 w-20 bg-muted rounded animate-pulse" />
            </div>
            <div className="space-y-1">
              <div className="h-3 w-16 bg-muted rounded animate-pulse" />
              <div className="h-5 w-20 bg-muted rounded animate-pulse" />
            </div>
          </div>
        </div>
        <div className="mt-6">
          <div className="h-10 w-full bg-muted rounded animate-pulse" />
        </div>
      </CardContent>
    </Card>
  )
}
