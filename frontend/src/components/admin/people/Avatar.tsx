export function Avatar({ name, email }: { name: string | null; email: string }) {
  const initial = (name || email || '?').trim().charAt(0).toUpperCase()
  return (
    <div className="w-9 h-9 rounded-full bg-green-100 text-green-700 font-semibold flex items-center justify-center text-sm shrink-0">
      {initial}
    </div>
  )
}
