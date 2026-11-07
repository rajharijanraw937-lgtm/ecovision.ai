// EcoVision AI service worker: shows Web Push notifications and opens the related page on click.
self.addEventListener('push', event => {
  let data = { title: 'EcoVision AI', body: '', url: '/dashboard/notifications' }
  try { data = { ...data, ...event.data.json() } } catch (e) { if (event.data) data.body = event.data.text() }
  event.waitUntil(self.registration.showNotification(data.title, {
    body: data.body, data: { url: data.url }, icon: '/eco-icon.svg', badge: '/eco-icon.svg', tag: data.url,
  }))
})

self.addEventListener('notificationclick', event => {
  event.notification.close()
  const url = new URL((event.notification.data && event.notification.data.url) || '/dashboard', self.location.origin).href
  event.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(wins => {
    const open = wins.find(w => w.url.startsWith(self.location.origin))
    if (open) { open.navigate(url); return open.focus() }
    return self.clients.openWindow(url)
  }))
})
