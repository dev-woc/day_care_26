import { type StaffWithCerts, type CertificationItem } from '@/lib/api'
import { CertBadge, CERT_LABELS } from './CertBadge'
import { Skeleton } from '@/components/ui/skeleton'
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow
} from '@/components/ui/table'

const CERT_TYPES = [
  'cpr_first_aid',
  'background_check',
  'state_license',
  'continuing_ed',
  'food_handler',
] as const

interface Props {
  staff: StaffWithCerts[]
  loading: boolean
  issuesOnly: boolean
}

function hasIssue(s: StaffWithCerts) {
  return s.certifications.some(c => c.status === 'expired' || c.status === 'expiring_soon')
}

export function CertTracker({ staff, loading, issuesOnly }: Props) {
  const displayed = issuesOnly ? staff.filter(hasIssue) : staff

  if (loading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3, 4, 5].map(i => (
          <Skeleton key={i} className="h-12 w-full bg-slate-800" />
        ))}
      </div>
    )
  }

  if (displayed.length === 0) {
    return (
      <div className="text-center py-12 text-slate-400">
        {issuesOnly
          ? '✅ No certification issues found — all staff are current'
          : 'No staff records found'}
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <Table>
        <TableHeader>
          <TableRow className="border-slate-700 hover:bg-transparent">
            <TableHead className="text-slate-400 font-medium w-48">Staff Member</TableHead>
            <TableHead className="text-slate-400 font-medium w-24">Role</TableHead>
            {CERT_TYPES.map(type => (
              <TableHead key={type} className="text-slate-400 font-medium text-center min-w-[100px]">
                {CERT_LABELS[type]}
              </TableHead>
            ))}
          </TableRow>
        </TableHeader>
        <TableBody>
          {displayed.map(member => {
            const certMap = new Map<string, CertificationItem>()
            member.certifications.forEach(c => certMap.set(c.cert_type, c))
            const hasAnyIssue = hasIssue(member)

            return (
              <TableRow
                key={member.id}
                className={`border-slate-700 transition-colors ${
                  hasAnyIssue ? 'bg-slate-800/50' : 'hover:bg-slate-800/30'
                }`}
              >
                <TableCell className="font-medium text-white">{member.name}</TableCell>
                <TableCell className="text-slate-400 text-xs capitalize">
                  {member.role.replace(/_/g, ' ')}
                </TableCell>
                {CERT_TYPES.map(type => (
                  <TableCell key={type} className="text-center">
                    <CertBadge cert={certMap.get(type)} />
                  </TableCell>
                ))}
              </TableRow>
            )
          })}
        </TableBody>
      </Table>
    </div>
  )
}
