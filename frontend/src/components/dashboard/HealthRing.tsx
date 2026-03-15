import { motion } from 'framer-motion'

const RADIUS = 54
const CIRCUMFERENCE = 2 * Math.PI * RADIUS

function getColor(score: number) {
  if (score >= 80) return '#22C55E'
  if (score >= 60) return '#F59E0B'
  return '#EF4444'
}

interface Props {
  score: number
  loading?: boolean
}

export function HealthRing({ score, loading = false }: Props) {
  const offset = CIRCUMFERENCE * (1 - score / 100)
  const color = getColor(score)

  if (loading) {
    return (
      <div className="relative w-[140px] h-[140px] flex items-center justify-center">
        <div className="w-[140px] h-[140px] rounded-full border-[10px] border-slate-800 animate-pulse" />
      </div>
    )
  }

  return (
    <div className="relative w-[140px] h-[140px] flex items-center justify-center">
      <svg width="140" height="140" className="-rotate-90 absolute inset-0">
        <circle cx="70" cy="70" r={RADIUS} fill="none" stroke="#1E293B" strokeWidth="10" />
        <motion.circle
          cx="70" cy="70" r={RADIUS}
          fill="none"
          stroke={color}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={CIRCUMFERENCE}
          initial={{ strokeDashoffset: CIRCUMFERENCE }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 0.8, ease: 'easeOut' }}
        />
      </svg>
      <div className="relative z-10 text-center">
        <span className="text-3xl font-bold text-white">{score}</span>
        <p className="text-xs text-slate-400 mt-0.5">Health Score</p>
      </div>
    </div>
  )
}
