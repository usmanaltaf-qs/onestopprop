'use client'

import { useSession } from 'next-auth/react'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import Link from 'next/link'
import { ArrowRight, Plus } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { SavingsSummary, SavingsSummarySkeleton } from '@/components/SavingsSummary'
import { ContractTable } from '@/components/ContractRow'
import { AgentStatusBanner } from '@/components/AgentStatusBanner'
import { PostcodeSearch } from '@/components/PostcodeSearch'
import { api } from '@/lib/api'
import { useSearchStore } from '@/stores/useSearchStore'

export default function DashboardPage() {
  const { data: session } = useSession()
  const { postcode, isSearching } = useSearchStore()

  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ['dashboard-summary'],
    queryFn: async () => {
      const response = await api.getDashboardSummary()
      return response.data
    },
  })

  const { data: contracts, isLoading: contractsLoading } = useQuery({
    queryKey: ['contracts'],
    queryFn: async () => {
      const response = await api.getContracts()
      return response.data || []
    },
  })

  const firstName = session?.user?.name?.split(' ')[0] || 'there'

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1 className="text-2xl md:text-3xl font-serif text-gray-900">
            Welcome back, {firstName}
          </h1>
          <p className="text-muted-foreground mt-1">
            Here's an overview of your home services
          </p>
        </motion.div>

        <div className="flex items-center gap-3">
          <Link href="/dashboard/services/broadband">
            <Button>
              <Plus className="mr-2 h-4 w-4" />
              Add Service
            </Button>
          </Link>
        </div>
      </div>

      {/* Agent Status Banner */}
      {isSearching && <AgentStatusBanner />}

      {/* Postcode Search (if no postcode set) */}
      {!postcode && !contracts?.length && (
        <Card className="bg-primary/5 border-primary/20">
          <CardContent className="p-6">
            <div className="flex flex-col md:flex-row md:items-center gap-4">
              <div className="flex-1">
                <h3 className="font-semibold text-lg mb-1">
                  Find deals in your area
                </h3>
                <p className="text-sm text-muted-foreground">
                  Enter your postcode to search for the best deals on all your home services.
                </p>
              </div>
              <div className="w-full md:w-auto md:min-w-[400px]">
                <PostcodeSearch variant="compact" />
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Savings Summary */}
      {summaryLoading ? (
        <SavingsSummarySkeleton />
      ) : summary ? (
        <SavingsSummary summary={summary} />
      ) : null}

      {/* Contracts Table */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Your Contracts</CardTitle>
          {contracts && contracts.length > 0 && (
            <Link href="/dashboard/reminders" className="text-sm text-primary hover:underline flex items-center gap-1">
              Manage reminders
              <ArrowRight className="h-4 w-4" />
            </Link>
          )}
        </CardHeader>
        <CardContent>
          {contractsLoading ? (
            <div className="space-y-4">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="h-16 bg-muted rounded animate-pulse" />
              ))}
            </div>
          ) : (
            <ContractTable contracts={contracts || []} />
          )}
        </CardContent>
      </Card>

      {/* Quick Actions */}
      {contracts && contracts.length > 0 && (
        <div className="grid md:grid-cols-2 gap-4">
          <Card className="hover:shadow-md transition-shadow cursor-pointer">
            <Link href="/dashboard/services/broadband">
              <CardContent className="p-6 flex items-center gap-4">
                <div className="h-12 w-12 rounded-full bg-blue-100 flex items-center justify-center">
                  <span className="text-2xl">📡</span>
                </div>
                <div>
                  <h3 className="font-semibold">Compare Broadband</h3>
                  <p className="text-sm text-muted-foreground">
                    Find faster speeds at better prices
                  </p>
                </div>
                <ArrowRight className="ml-auto h-5 w-5 text-muted-foreground" />
              </CardContent>
            </Link>
          </Card>

          <Card className="hover:shadow-md transition-shadow cursor-pointer">
            <Link href="/dashboard/services/electricity">
              <CardContent className="p-6 flex items-center gap-4">
                <div className="h-12 w-12 rounded-full bg-yellow-100 flex items-center justify-center">
                  <span className="text-2xl">⚡</span>
                </div>
                <div>
                  <h3 className="font-semibold">Switch Energy</h3>
                  <p className="text-sm text-muted-foreground">
                    Save on your gas and electricity bills
                  </p>
                </div>
                <ArrowRight className="ml-auto h-5 w-5 text-muted-foreground" />
              </CardContent>
            </Link>
          </Card>
        </div>
      )}
    </div>
  )
}
