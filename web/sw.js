// Receives what the Android share menu sends (see share_target in manifest.webmanifest). The share
// arrives as a POST to ./share, which never reaches the network: it is kept in this phone's cache
// for the page to read and delete, and the phone is sent on to the page.
const SHARED = "banyan-shared";

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "POST" || url.pathname !== new URL("share", self.registration.scope).pathname) return;
  event.respondWith(receive(event.request));
});

async function receive(request) {
  const form = await request.formData();
  await caches.delete(SHARED);
  const cache = await caches.open(SHARED);
  const shot = form.get("shot");
  if (shot instanceof File && shot.size) {
    await cache.put("image", new Response(shot, { headers: { "content-type": shot.type } }));
  }
  const text = ["title", "text", "url"].map((key) => form.get(key)).filter((v) => typeof v === "string" && v.trim()).join("\n");
  if (text) await cache.put("text", new Response(text));
  return Response.redirect(new URL("./?shared=1", self.registration.scope), 303);
}
