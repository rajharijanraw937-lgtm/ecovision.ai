export default function LoadingSpinner({ size = 'md' }: { size?: 'sm' | 'md' | 'lg' }) {
  const s = { sm: 'h-5 w-5', md: 'h-8 w-8', lg: 'h-12 w-12' }[size]
  return <div className={`animate-spin rounded-full border-t-2 border-b-2 border-green-700 ${s}`} />
}
