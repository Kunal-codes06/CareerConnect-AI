const VARIANT_CLASSES = {
  green: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  amber: 'bg-amber-50 text-amber-700 border-amber-200',
  red: 'bg-rose-50 text-rose-700 border-rose-200',
  blue: 'bg-blue-50 text-blue-700 border-blue-200',
  violet: 'bg-violet-50 text-violet-700 border-violet-200',
  slate: 'bg-slate-100 text-slate-700 border-slate-200',
}

export function getEligibilityVariant(status) {
  switch (status) {
    case 'Eligible':
      return 'green'
    case 'Potentially Eligible':
      return 'amber'
    case 'Not Eligible':
      return 'red'
    default:
      return 'slate'
  }
}

export default function StatusBadge({ label, variant = 'slate' }) {
  const cls = VARIANT_CLASSES[variant] || VARIANT_CLASSES.slate
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${cls}`}>
      {label}
    </span>
  )
}
