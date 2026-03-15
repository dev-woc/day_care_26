import { useEffect, useState } from 'react'
import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  LayoutDashboard,
  ShieldCheck,
  Users,
  FileText,
  Bell,
  Settings,
  HelpCircle,
} from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { cn } from '@/lib/utils'
import { api } from '@/lib/api'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/compliance', label: 'Compliance', icon: ShieldCheck },
  { to: '/ratios', label: 'Staff Ratios', icon: Users },
  { to: '/reports', label: 'Parent Reports', icon: FileText },
  { to: '/alerts', label: 'Alerts', icon: Bell, showBadge: true },
]

export function Sidebar() {
  const [alertCount, setAlertCount] = useState(0)

  useEffect(() => {
    api.getAlertCount()
      .then(d => setAlertCount(d.count))
      .catch(() => {})

    const id = setInterval(() => {
      api.getAlertCount()
        .then(d => setAlertCount(d.count))
        .catch(() => {})
    }, 60_000)
    return () => clearInterval(id)
  }, [])

  return (
    <motion.aside
      initial={{ x: -20, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.2 }}
      className="w-64 h-screen bg-slate-900 border-r border-slate-800 flex flex-col fixed left-0 top-0 z-10"
    >
      <div className="px-6 py-5">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center">
            <span className="text-white text-xs font-bold">CS</span>
          </div>
          <div>
            <p className="text-white font-semibold text-sm leading-tight">ChildcareOS</p>
            <p className="text-slate-500 text-xs">Sunshine Learning</p>
          </div>
        </div>
      </div>

      <Separator className="bg-slate-800" />

      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map(({ to, label, icon: Icon, showBadge }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors',
                isActive
                  ? 'bg-slate-800 text-white'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
              )
            }
          >
            <Icon size={18} />
            <span className="flex-1">{label}</span>
            {showBadge && alertCount > 0 && (
              <Badge
                variant="destructive"
                className="h-5 min-w-5 px-1 text-xs flex items-center justify-center"
              >
                {alertCount}
              </Badge>
            )}
          </NavLink>
        ))}
      </nav>

      <Separator className="bg-slate-800" />

      <div className="px-3 py-4 space-y-1">
        <button className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition-colors w-full">
          <Settings size={18} />
          Settings
        </button>
        <button className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition-colors w-full">
          <HelpCircle size={18} />
          Help
        </button>
      </div>
    </motion.aside>
  )
}
