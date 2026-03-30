'use client'

import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useSession } from 'next-auth/react'
import { motion } from 'framer-motion'
import { Bell, Mail, RefreshCw, Send, Clock, CheckCircle } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { ReminderList } from '@/components/ReminderToggle'
import { useToast } from '@/components/ui/use-toast'
import { api } from '@/lib/api'
import { formatDate, getCategoryName } from '@/lib/utils'
import { Reminder, SentReminder } from '@/types'

export default function RemindersPage() {
  const { data: session } = useSession()
  const { toast } = useToast()
  const queryClient = useQueryClient()

  const { data: reminders, isLoading: remindersLoading } = useQuery({
    queryKey: ['reminders'],
    queryFn: async () => {
      const response = await api.getReminders()
      return response.data || []
    },
  })

  const { data: sentReminders, isLoading: sentLoading } = useQuery({
    queryKey: ['sent-reminders'],
    queryFn: async () => {
      const response = await api.getSentReminders()
      return response.data || []
    },
  })

  const handleReminderUpdate = (updated: Reminder) => {
    queryClient.setQueryData<Reminder[]>(['reminders'], (old) =>
      old?.map((r) => (r.id === updated.id ? updated : r)) || []
    )
  }

  const handleResendVerification = async () => {
    try {
      const response = await api.resendVerificationEmail()
      if (response.success) {
        toast({
          title: 'Verification email sent',
          description: 'Please check your inbox.',
          variant: 'default',
        })
      } else {
        toast({
          title: 'Error',
          description: response.error || 'Failed to send verification email.',
          variant: 'destructive',
        })
      }
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to send verification email.',
        variant: 'destructive',
      })
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-2xl md:text-3xl font-serif text-gray-900">
          Reminder Settings
        </h1>
        <p className="text-muted-foreground mt-1">
          Configure when you want to be reminded about expiring contracts
        </p>
      </motion.div>

      {/* Email Settings */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Mail className="h-5 w-5" />
            Email Notifications
          </CardTitle>
          <CardDescription>
            Reminders will be sent to your registered email address
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 bg-muted/50 rounded-lg">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center">
                <Mail className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="font-medium">{session?.user?.email}</p>
                <p className="text-sm text-muted-foreground flex items-center gap-1">
                  <CheckCircle className="h-3 w-3 text-green-600" />
                  Verified
                </p>
              </div>
            </div>
            <Button variant="outline" size="sm" onClick={handleResendVerification}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Resend Verification
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Service Reminders */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Bell className="h-5 w-5" />
            Service Reminders
          </CardTitle>
          <CardDescription>
            Toggle reminders on or off for each of your contracts and choose when to be notified
          </CardDescription>
        </CardHeader>
        <CardContent>
          {remindersLoading ? (
            <div className="space-y-3">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="h-20 bg-muted rounded-lg animate-pulse" />
              ))}
            </div>
          ) : (
            <ReminderList
              reminders={reminders || []}
              onUpdate={handleReminderUpdate}
            />
          )}
        </CardContent>
      </Card>

      {/* Sent Reminders Log */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Send className="h-5 w-5" />
            Sent Reminders
          </CardTitle>
          <CardDescription>
            History of reminder emails we've sent you
          </CardDescription>
        </CardHeader>
        <CardContent>
          {sentLoading ? (
            <div className="space-y-3">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="h-16 bg-muted rounded animate-pulse" />
              ))}
            </div>
          ) : sentReminders && sentReminders.length > 0 ? (
            <div className="space-y-4">
              {sentReminders.map((reminder, index) => (
                <motion.div
                  key={reminder.id}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className="flex items-center justify-between p-4 rounded-lg border"
                >
                  <div className="flex items-center gap-4">
                    <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center">
                      <Clock className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">{reminder.serviceName}</p>
                      <p className="text-sm text-muted-foreground">
                        {reminder.providerMentioned} mentioned • {formatDate(reminder.sentAt)}
                      </p>
                    </div>
                  </div>
                  <div>
                    {reminder.actionTaken ? (
                      <Badge
                        variant={
                          reminder.actionTaken === 'switched'
                            ? 'success'
                            : reminder.actionTaken === 'renewed'
                            ? 'default'
                            : 'secondary'
                        }
                      >
                        {reminder.actionTaken === 'switched' && 'Switched'}
                        {reminder.actionTaken === 'renewed' && 'Renewed'}
                        {reminder.actionTaken === 'dismissed' && 'Dismissed'}
                      </Badge>
                    ) : (
                      <Badge variant="outline">Pending</Badge>
                    )}
                  </div>
                </motion.div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <Send className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
              <p className="text-muted-foreground">No reminders sent yet.</p>
              <p className="text-sm text-muted-foreground mt-1">
                We'll notify you when your contracts are about to expire.
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
