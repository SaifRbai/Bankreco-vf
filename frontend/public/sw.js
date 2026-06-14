/* Service worker BankReco — rend l'application installable et tolérante au hors-ligne.
 * Stratégies :
 *  - Requêtes API : toujours réseau (jamais de cache — données sensibles et temps réel).
 *  - Navigations : réseau d'abord, repli sur le shell en cache si hors-ligne.
 *  - Assets statiques (js/css/images/fonts) : cache d'abord, mise en cache au fil de l'eau.
 */
const CACHE_NAME = 'bankreco-v1'
const APP_SHELL = ['/', '/manifest.webmanifest', '/logo.png', '/favicon.svg']

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL)).then(() => self.skipWaiting())
  )
})

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  )
})

self.addEventListener('fetch', (event) => {
  const { request } = event
  const url = new URL(request.url)

  if (request.method !== 'GET' || url.origin !== self.location.origin) return
  if (url.pathname.startsWith('/api/')) return

  // Navigations SPA : réseau d'abord, shell en cache si hors-ligne
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request)
        .then((response) => {
          const copy = response.clone()
          caches.open(CACHE_NAME).then((cache) => cache.put('/', copy))
          return response
        })
        .catch(() => caches.match('/'))
    )
    return
  }

  // Assets statiques : cache d'abord
  event.respondWith(
    caches.match(request).then((cached) => {
      if (cached) return cached
      return fetch(request).then((response) => {
        if (response.ok) {
          const copy = response.clone()
          caches.open(CACHE_NAME).then((cache) => cache.put(request, copy))
        }
        return response
      })
    })
  )
})
