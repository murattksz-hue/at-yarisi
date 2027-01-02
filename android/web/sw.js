const cacheName='atanaliz-v51'
self.addEventListener('install',e=>e.waitUntil(caches.open(cacheName).then(c=>c.addAll(['./','index.html','style.css','mark.svg','icon192.png','icon512.png','form.js','video.js','video.json','style-data.json','profiles.json','archive.json','app.js','app.webmanifest']))))
self.addEventListener('fetch',e=>{if(new URL(e.request.url).origin===location.origin)e.respondWith(caches.open(cacheName).then(async c=>await c.match(e.request)||fetch(e.request)))})
