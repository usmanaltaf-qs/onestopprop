'use client'

import Link from 'next/link'
import { motion } from 'framer-motion'
import { ArrowRight, AlertTriangle, CheckCircle, XCircle } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Contract, ContractStatus } from '@/types'
import {
  formatCurrency,
  formatDate,
  getDaysUntil,
  getStatusLabel,
  getCategoryName,
} from '@/lib/utils'

interface ContractRowProps {
  contract: Contract
  index?: number
}

export function ContractRow({ contract, index = 0 }: ContractRowProps) {
  const daysUntil = getDaysUntil(contract.endDate)
  const status = getContractStatusFromDays(daysUntil)

  const StatusIcon = {
    active: CheckCircle,
    'expiring-soon': AlertTriangle,
    expired: XCircle,
  }[status]

  const statusVariant = {
    active: 'success',
    'expiring-soon': 'warning',
    expired: 'danger',
  }[status] as 'success' | 'warning' | 'danger'

  return (
    <motion.tr
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.05 }}
      className="border-b transition-colors hover:bg-muted/50"
    >
      {/* Provider */}
      <td className="p-4">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-lg bg-muted flex items-center justify-center">
            <img
              src={contract.providerLogo || '/placeholder-logo.png'}
              alt={contract.providerName}
              className="h-8 w-8 object-contain"
            />
          </div>
          <div>
            <p className="font-medium">{contract.providerName}</p>
            <p className="text-sm text-muted-foreground">
              {getCategoryName(contract.category)}
            </p>
          </div>
        </div>
      </td>

      {/* Monthly Cost */}
      <td className="p-4">
        <span className="font-semibold">
          {formatCurrency(contract.monthlyPrice)}
        </span>
        <span className="text-sm text-muted-foreground">/mo</span>
      </td>

      {/* End Date */}
      <td className="p-4 text-muted-foreground">
        {formatDate(contract.endDate)}
      </td>

      {/* Days Until Expiry */}
      <td className="p-4">
        <DaysChip days={daysUntil} status={status} />
      </td>

      {/* Status */}
      <td className="p-4">
        <Badge variant={statusVariant} className="gap-1">
          <StatusIcon className="h-3 w-3" />
          {getStatusLabel(status)}
        </Badge>
      </td>

      {/* Action */}
      <td className="p-4">
        <Button asChild size="sm" variant="outline">
          <Link href={`/dashboard/services/${contract.category}`}>
            Switch
            <ArrowRight className="ml-1 h-4 w-4" />
          </Link>
        </Button>
      </td>
    </motion.tr>
  )
}

function DaysChip({ days, status }: { days: number; status: ContractStatus }) {
  const bgColor = {
    active: 'bg-green-100 text-green-800',
    'expiring-soon': 'bg-amber-100 text-amber-800',
    expired: 'bg-red-100 text-red-800',
  }[status]

  if (days < 0) {
    return (
      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${bgColor}`}>
        Expired {Math.abs(days)} days ago
      </span>
    )
  }

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${bgColor}`}>
      {days} days left
    </span>
  )
}

function getContractStatusFromDays(days: number): ContractStatus {
  if (days < 0) return 'expired'
  if (days <= 60) return 'expiring-soon'
  return 'active'
}

// Table wrapper component
export function ContractTable({ contracts }: { contracts: Contract[] }) {
  if (contracts.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground">No contracts found.</p>
        <p className="text-sm text-muted-foreground mt-1">
          Start by searching for services in your area.
        </p>
      </div>
    )
  }

  return (
    <div className="overflow-x-auto rounded-lg border">
      <table className="w-full">
        <thead className="bg-muted/50">
          <tr>
            <th className="p-4 text-left text-sm font-medium text-muted-foreground">
              Provider
            </th>
            <th className="p-4 text-left text-sm font-medium text-muted-foreground">
              Monthly Cost
            </th>
            <th className="p-4 text-left text-sm font-medium text-muted-foreground">
              End Date
            </th>
            <th className="p-4 text-left text-sm font-medium text-muted-foreground">
              Time Left
            </th>
            <th className="p-4 text-left text-sm font-medium text-muted-foreground">
              Status
            </th>
            <th className="p-4 text-left text-sm font-medium text-muted-foreground">
              Action
            </th>
          </tr>
        </thead>
        <tbody>
          {contracts.map((contract, index) => (
            <ContractRow key={contract.id} contract={contract} index={index} />
          ))}
        </tbody>
      </table>
    </div>
  )
}
