'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'
import {
  Flame,
  Zap,
  Wifi,
  Home,
  Shield,
  Droplets,
  Building2,
  Wrench,
  Truck,
  ArrowRight,
  Bell,
  CheckCircle,
  Users,
  PoundSterling,
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { PostcodeSearch } from '@/components/PostcodeSearch'
import { SERVICE_CATEGORIES } from '@/lib/utils'

const iconMap: Record<string, React.ComponentType<{ className?: string }>> = {
  Flame,
  Zap,
  Wifi,
  Home,
  Shield,
  Droplets,
  Building2,
  Wrench,
  Truck,
}

const howItWorks = [
  {
    step: 1,
    title: 'Enter your postcode',
    description: 'Tell us where you live to find local deals',
    icon: Home,
  },
  {
    step: 2,
    title: 'Agent searches for you',
    description: 'Our smart agent scans all providers in seconds',
    icon: Zap,
  },
  {
    step: 3,
    title: 'Compare the best deals',
    description: 'See side-by-side comparisons of prices and features',
    icon: CheckCircle,
  },
  {
    step: 4,
    title: 'Get set up',
    description: 'Switch easily and start saving immediately',
    icon: ArrowRight,
  },
]

const stats = [
  { value: '£340', label: 'Average annual savings' },
  { value: '50,000+', label: 'Happy homeowners' },
  { value: '9', label: 'Services compared' },
  { value: '100+', label: 'Trusted providers' },
]

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-hero/95 backdrop-blur-sm border-b border-white/10">
        <div className="container mx-auto px-4 h-16 flex items-center justify-between">
          <Link href="/" className="text-2xl font-serif text-white">
            OneStopProp
          </Link>
          <div className="flex items-center gap-4">
            <Link href="/login">
              <Button variant="ghost" className="text-white hover:text-white hover:bg-white/10">
                Sign in
              </Button>
            </Link>
            <Link href="/register">
              <Button className="bg-primary hover:bg-primary/90">
                Get Started
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative bg-hero min-h-[90vh] flex items-center pt-16">
        {/* Background Pattern */}
        <div className="absolute inset-0 bg-[url('/grid-pattern.svg')] opacity-5" />
        
        <div className="container mx-auto px-4 py-20">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            {/* Hero Content */}
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6 }}
            >
              <h1 className="font-serif text-4xl md:text-5xl lg:text-6xl text-white leading-tight mb-6">
                Every home service,{' '}
                <span className="text-primary-300">one search.</span>
              </h1>
              <p className="text-lg text-gray-300 mb-8 max-w-lg">
                Moving into a new home? Find and compare the best deals on gas, electricity, 
                broadband, insurance and more — all in one place.
              </p>
              
              <PostcodeSearch variant="hero" />
              
              <p className="mt-4 text-sm text-gray-400">
                Join 50,000+ UK homeowners saving money on their bills
              </p>
            </motion.div>

            {/* Hero Illustration */}
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="hidden lg:block"
            >
              <div className="relative">
                {/* Property Card Mockup */}
                <Card className="bg-white/10 backdrop-blur border-white/20 text-white overflow-hidden">
                  <CardContent className="p-6">
                    <div className="flex items-center gap-4 mb-6">
                      <div className="h-12 w-12 rounded-full bg-primary/20 flex items-center justify-center">
                        <Home className="h-6 w-6 text-primary-300" />
                      </div>
                      <div>
                        <p className="font-semibold">SW1A 1AA</p>
                        <p className="text-sm text-gray-400">Westminster, London</p>
                      </div>
                    </div>
                    
                    <div className="space-y-3">
                      {['Gas', 'Electricity', 'Broadband'].map((service, i) => (
                        <motion.div
                          key={service}
                          initial={{ opacity: 0, x: -10 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.5 + i * 0.1 }}
                          className="flex items-center justify-between p-3 rounded-lg bg-white/5"
                        >
                          <span>{service}</span>
                          <span className="text-primary-300 font-semibold">
                            {['£42/mo', '£35/mo', '£28/mo'][i]}
                          </span>
                        </motion.div>
                      ))}
                    </div>
                    
                    <div className="mt-6 pt-6 border-t border-white/10">
                      <div className="flex items-center justify-between">
                        <span className="text-gray-400">Potential savings</span>
                        <span className="text-2xl font-bold text-primary-300">£340/year</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>
                
                {/* Floating badges */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.8 }}
                  className="absolute -bottom-4 -left-4 bg-primary text-white px-4 py-2 rounded-full text-sm font-medium shadow-lg"
                >
                  ✓ Best deals found
                </motion.div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-cream py-20">
        <div className="container mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="font-serif text-3xl md:text-4xl text-gray-900 mb-4">
              How it works
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              Setting up your new home has never been easier. Our smart agent does the hard work for you.
            </p>
          </motion.div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {howItWorks.map((item, index) => (
              <motion.div
                key={item.step}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="relative"
              >
                <div className="text-center">
                  <div className="inline-flex items-center justify-center h-16 w-16 rounded-full bg-primary/10 text-primary mb-4">
                    <item.icon className="h-8 w-8" />
                  </div>
                  <div className="absolute top-8 left-1/2 w-full h-0.5 bg-primary/20 -z-10 hidden lg:block" 
                       style={{ display: index === 3 ? 'none' : undefined }} />
                  <h3 className="font-semibold text-lg text-gray-900 mb-2">
                    {item.title}
                  </h3>
                  <p className="text-gray-600 text-sm">
                    {item.description}
                  </p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Service Categories */}
      <section className="bg-white py-20">
        <div className="container mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="font-serif text-3xl md:text-4xl text-gray-900 mb-4">
              All your home services
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              Compare deals across 9 essential services and find the best options for your home.
            </p>
          </motion.div>

          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-3 gap-4">
            {SERVICE_CATEGORIES.map((category, index) => {
              const Icon = iconMap[category.icon] || Home
              return (
                <motion.div
                  key={category.id}
                  initial={{ opacity: 0, scale: 0.95 }}
                  whileInView={{ opacity: 1, scale: 1 }}
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.05 }}
                  whileHover={{ y: -4 }}
                >
                  <Card className="cursor-pointer hover:shadow-md transition-all border-2 hover:border-primary/20">
                    <CardContent className="p-6 text-center">
                      <div className="inline-flex items-center justify-center h-12 w-12 rounded-full bg-primary/10 text-primary mb-3">
                        <Icon className="h-6 w-6" />
                      </div>
                      <h3 className="font-semibold text-gray-900">{category.name}</h3>
                      <p className="text-sm text-gray-500 mt-1">{category.description}</p>
                    </CardContent>
                  </Card>
                </motion.div>
              )
            })}
          </div>
        </div>
      </section>

      {/* Reminder Feature */}
      <section className="bg-cream-dark py-20">
        <div className="container mx-auto px-4">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              <div className="inline-flex items-center gap-2 text-primary mb-4">
                <Bell className="h-5 w-5" />
                <span className="text-sm font-medium">Smart Reminders</span>
              </div>
              <h2 className="font-serif text-3xl md:text-4xl text-gray-900 mb-4">
                Never miss a better deal
              </h2>
              <p className="text-gray-600 mb-6">
                We track your contract end dates and send you email reminders before they expire. 
                Never get stuck on expensive rolling contracts again.
              </p>
              <ul className="space-y-3">
                {[
                  'Automatic contract tracking',
                  'Email reminders 30, 60, or 90 days before expiry',
                  'Personalized better deal suggestions',
                ].map((item, i) => (
                  <li key={i} className="flex items-center gap-3">
                    <CheckCircle className="h-5 w-5 text-primary" />
                    <span className="text-gray-700">{item}</span>
                  </li>
                ))}
              </ul>
              <Link href="/register">
                <Button className="mt-8" size="lg">
                  Start Saving Now
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </Link>
            </motion.div>

            {/* Email Preview Mockup */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              <Card className="shadow-xl">
                <CardContent className="p-6">
                  <div className="flex items-center gap-3 pb-4 border-b">
                    <div className="h-10 w-10 rounded-full bg-primary flex items-center justify-center text-white font-bold">
                      O
                    </div>
                    <div>
                      <p className="font-semibold text-sm">OneStopProp</p>
                      <p className="text-xs text-gray-500">reminders@onestopprop.co.uk</p>
                    </div>
                  </div>
                  <div className="py-4">
                    <p className="font-semibold text-lg mb-2">
                      Your broadband contract expires in 30 days
                    </p>
                    <p className="text-gray-600 text-sm mb-4">
                      Hi Sarah, your BT Fibre contract ends on 15th April. We found 3 better deals 
                      that could save you £8/month.
                    </p>
                    <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-4">
                      <p className="text-sm text-green-800 font-medium">
                        💡 Best alternative: Virgin Media 350Mbps at £32/mo
                      </p>
                    </div>
                    <Button size="sm" className="w-full">
                      View All Deals
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Stats Bar */}
      <section className="bg-hero py-16">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="text-center"
              >
                <p className="text-3xl md:text-4xl font-bold text-white mb-2">
                  {stat.value}
                </p>
                <p className="text-gray-400 text-sm">{stat.label}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="bg-cream py-20">
        <div className="container mx-auto px-4 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2 className="font-serif text-3xl md:text-4xl text-gray-900 mb-4">
              Ready to save on your home bills?
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto mb-8">
              Join thousands of UK homeowners who have already found better deals with OneStopProp.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/register">
                <Button size="lg" className="px-8">
                  Get Started Free
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </Link>
              <Link href="/login">
                <Button size="lg" variant="outline" className="px-8">
                  Sign In
                </Button>
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-hero-light py-12">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-8">
            <div>
              <Link href="/" className="text-2xl font-serif text-white">
                OneStopProp
              </Link>
              <p className="text-gray-400 text-sm mt-2">
                Your complete property setup companion.
              </p>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Services</h4>
              <ul className="space-y-2">
                {['Gas', 'Electricity', 'Broadband', 'Insurance'].map((item) => (
                  <li key={item}>
                    <Link href={`/services/${item.toLowerCase()}`} className="text-gray-400 hover:text-white text-sm">
                      {item}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Company</h4>
              <ul className="space-y-2">
                {['About', 'Contact', 'Privacy', 'Terms'].map((item) => (
                  <li key={item}>
                    <Link href={`/${item.toLowerCase()}`} className="text-gray-400 hover:text-white text-sm">
                      {item}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Support</h4>
              <ul className="space-y-2">
                {['Help Centre', 'FAQs', 'Contact Us'].map((item) => (
                  <li key={item}>
                    <Link href="#" className="text-gray-400 hover:text-white text-sm">
                      {item}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          </div>
          <div className="border-t border-white/10 mt-8 pt-8 text-center">
            <p className="text-gray-400 text-sm">
              © {new Date().getFullYear()} OneStopProp. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}
