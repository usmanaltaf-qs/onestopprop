'use client'

import { useState, useCallback } from 'react'
import { Switch } from '@/components/ui/switch'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { api } from '@/lib/api'
import { useToast } from '@/components/ui/use-toast'
import { debounce, getCategoryName } from '@/lib/utils'
import { Reminder, ServiceCategory } from '@/types'
import { Bell, BellOff, Clock } from 'lucide-react'

interface ReminderToggleProps {
  reminder: Reminder
  onUpdate?: (reminder: Reminder) => void
}

export function ReminderToggle({ reminder, onUpdate }: ReminderToggleProps) {
  const [isEnabled, setIsEnabled] = useState(reminder.enabled)
  const [leadDays, setLeadDays] = useState(reminder.leadDays)
  const [isUpdating, setIsUpdating] = useState(false)
  const { toast } = useToast()

  // Debounced API call
  const debouncedUpdate = useCallback(
    debounce(async (contractId: string, data: { enabled?: boolean; leadDays?: number }) => {
      setIsUpdating(true)
      try {
        const response = await api.updateReminder(contractId, data)
        if (response.success && response.data) {
          onUpdate?.(response.data)
          toast({
            title: 'Reminder updated',
            description: 'Your reminder preferences have been saved.',
            variant: 'default',
          })
        } else {
          toast({
            title: 'Error',
            description: response.error || 'Failed to update reminder',
            variant: 'destructive',
          })
        }
      } catch (error) {
        toast({
          title: 'Error',
          description: 'Failed to update reminder',
          variant: 'destructive',
        })
      } finally {
        setIsUpdating(false)
      }
    }, 500),
    [onUpdate, toast]
  )

  const handleToggle = (checked: boolean) => {
    setIsEnabled(checked)
    debouncedUpdate(reminder.contractId, { enabled: checked })
  }

  const handleLeadDaysChange = (value: string) => {
    const days = parseInt(value, 10)
    setLeadDays(days)
    debouncedUpdate(reminder.contractId, { leadDays: days })
  }

  return (
    <div className="flex items-center justify-between p-4 rounded-lg border bg-card">
      <div className="flex items-center gap-4">
        <div
          className={`p-2 rounded-full ${
            isEnabled ? 'bg-primary/10 text-primary' : 'bg-muted text-muted-foreground'
          }`}
        >
          {isEnabled ? <Bell className="h-5 w-5" /> : <BellOff className="h-5 w-5" />}
        </div>
        <div>
          <p className="font-medium">{getCategoryName(reminder.category)}</p>
          <p className="text-sm text-muted-foreground">
            {isEnabled ? `Remind ${leadDays} days before expiry` : 'Reminders disabled'}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {/* Lead Time Selector */}
        {isEnabled && (
          <div className="flex items-center gap-2">
            <Clock className="h-4 w-4 text-muted-foreground" />
            <Select
              value={leadDays.toString()}
              onValueChange={handleLeadDaysChange}
              disabled={isUpdating}
            >
              <SelectTrigger className="w-[120px]">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="30">30 days</SelectItem>
                <SelectItem value="60">60 days</SelectItem>
                <SelectItem value="90">90 days</SelectItem>
              </SelectContent>
            </Select>
          </div>
        )}

        {/* Toggle */}
        <div className="flex items-center gap-2">
          <Switch
            id={`reminder-${reminder.contractId}`}
            checked={isEnabled}
            onCheckedChange={handleToggle}
            disabled={isUpdating}
          />
          <Label
            htmlFor={`reminder-${reminder.contractId}`}
            className="text-sm font-medium cursor-pointer"
          >
            {isEnabled ? 'On' : 'Off'}
          </Label>
        </div>
      </div>
    </div>
  )
}

// List component for all reminders
interface ReminderListProps {
  reminders: Reminder[]
  onUpdate?: (reminder: Reminder) => void
}

export function ReminderList({ reminders, onUpdate }: ReminderListProps) {
  if (reminders.length === 0) {
    return (
      <div className="text-center py-8">
        <BellOff className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
        <p className="text-muted-foreground">No active contracts to set reminders for.</p>
        <p className="text-sm text-muted-foreground mt-1">
          Add some contracts first, then come back here to set up reminders.
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {reminders.map((reminder) => (
        <ReminderToggle
          key={reminder.id}
          reminder={reminder}
          onUpdate={onUpdate}
        />
      ))}
    </div>
  )
}
