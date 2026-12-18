self.addEventListener('fetch', event => {
  if (event.request.mode === 'navigate') event.respondWith(fetch(event.request).catch(() => new Response('Conéctate a Internet para usar AST.', {headers:{'Content-Type':'text/plain;charset=utf-8'}})));
});
