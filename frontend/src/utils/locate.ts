/** Find the user's position: precise GPS → network location → approximate city from the internet connection (GeoJS). */
export interface Located { lat: number; lon: number; approx: boolean; label: string }

const gps = (high: boolean, timeout: number) => new Promise<GeolocationPosition>((ok, fail) =>
  navigator.geolocation.getCurrentPosition(ok, fail, { enableHighAccuracy: high, timeout, maximumAge: high ? 0 : 600000 }))

async function byIp(): Promise<Located> {
  const r = await fetch('https://get.geojs.io/v1/ip/geo.json')
  const d = await r.json()
  const lat = parseFloat(d.latitude), lon = parseFloat(d.longitude)
  if (!r.ok || Number.isNaN(lat) || Number.isNaN(lon)) throw new Error('no ip location')
  return { lat, lon, approx: true, label: `approx. ${[d.city, d.region].filter(Boolean).join(', ') || 'your area'}` }
}

export async function locateUser(): Promise<Located> {
  let denied = false
  if (navigator.geolocation) {
    for (const [high, t] of [[true, 8000], [false, 15000]] as const) {
      try {
        const p = await gps(high, t)
        return { lat: p.coords.latitude, lon: p.coords.longitude, approx: false, label: 'your location' }
      } catch (e) {
        if ((e as GeolocationPositionError).code === 1) { denied = true; break }  // permission denied: don't retry GPS
      }
    }
  }
  try { return await byIp() } catch {
    throw new Error(denied ? 'Location permission is blocked. Allow location for this site (lock icon in the address bar) or search your city above.'
      : 'Could not detect your location. Search for your city or area above instead.')
  }
}
