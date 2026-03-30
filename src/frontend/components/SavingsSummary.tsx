'use client'

import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, TrendingDown, FileText, AlertTriangle } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { DashboardSummary } from '@/types'
import { formatCurrency } from '@/lib/utils'

interface SavingsSummaryProps {
  summary: DashboardSummary
}

export function SavingsSummary({ summary }: SavingsSummaryProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <SummaryCard
        title="Monthly Spend"
        value={summary.totalMonthlySpend}
        isCurrency
        icon={TrendingDown}
        color="text-blue-600"
        bgColor="bg-blue-100"
        delay={0}
      />
      <SummaryCard
        title="Potential Savings"
        value={summary.potentialSavings}
        isCurrency
        icon={TrendingUp}
        color="text-green-600"
        bgColor="bg-green-100"
        delay={0.1}
      />
      <SummaryCard
        title="Active Contracts"
        value={summary.activeContracts}
        icon={FileText}
        color="text-purple-600"
        bgColor="bg-purple-100"
        delay={0.2}
      />
      <SummaryCard
        title="Expiring Soon"
        value={summary.expiringContracts}
        icon={AlertTriangle}
        color="text-amber-600"
        bgColor="bg-amber-100"
        delay={0.3}
        highlight={summary.expiringContracts > 0}
      />
    </div>
  )
}

interface SummaryCardProps {
  title: string
  value: number
  isCurrency?: boolean
  icon: React.ComponentType<{ className?: string }>
  color: string
  bgColor: string
  delay: number
  highlight?: boolean
}

function SummaryCard({
  title,
  value,
  isCurrency = false,
  icon: Icon,
  color,
  bgColor,
  delay,
  highlight = false,
}: SummaryCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay }}
    >
      <Card className={highlight ? 'border-amber-300 bg-amber-50/50' : ''}>
        <CardContent className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-muted-foreground">{title}</p>
              <AnimatedNumber
                value={value}
                isCurrency={isCurrency}
                className="text-2xl font-bold mt-1"
              />
            </div>
            <div className={`p-3 rounded-full ${bgColor}`}>
              <Icon className={`h-6 w-6 ${color}`} />
            </div>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

interface AnimatedNumberProps {
  value: number
  isCurrency?: boolean
  className?: string
}

function AnimatedNumber({ value, isCurrency = false, className = '' }: AnimatedNumberProps) {
  const [displayValue, setDisplayValue] = useState(0)

  useEffect(() => {
    const duration = 1000 // 1 second
    const steps = 60
    const increment = value / steps
    let current = 0
    let step = 0

    const timer = setInterval(() => {
      step++
      current = Math.min(current + increment, value)
      setDisplayValue(Math.round(current * 100) / 100)

      if (step >= steps) {
        setDisplayValue(value)
        clearInterval(timer)
      }
    }, duration / steps)

    return () => clearInterval(timer)
  }, [value])

  return (
    <motion.p
      className={className}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      {isCurrency ? formatCurrency(displayValue) : displayValue}
    </motion.p>
  )
}

// Skeleton for loading state
export function SavingsSummarySkeleton() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {[...Array(4)].map((_, i) => (
        <Card key={i}>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div className="space-y-2">
                <div className="h-4 w-24 bg-muted rounded animate-pulse" />
                <div className="h-8 w-20 bg-muted rounded animate-pulse" />
              </div>
              <div className="h-12 w-12 bg-muted rounded-full animate-pulse" />
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
