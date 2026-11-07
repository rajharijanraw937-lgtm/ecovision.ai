const STYLES: Record<string, [string, string]> = {
  recyclable: ['bg-green-100 text-green-700', 'Recyclable'],
  non_recyclable: ['bg-red-100 text-red-700', 'Not recyclable'],
  special: ['bg-orange-100 text-orange-700', 'Special handling (e-waste)'],
}

export default function StatusBadge({ status }: { status: string }) {
  const [cls, label] = STYLES[status] || ['bg-gray-100 text-gray-600', status]
  return <span className={`badge ${cls}`}>{label}</span>
}
