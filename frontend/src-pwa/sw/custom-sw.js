import { precacheAndRoute, createHandlerBoundToURL } from "workbox-precaching";
import { registerRoute, NavigationRoute } from "workbox-routing";

// Список файлов сборки подставляет Quasar
precacheAndRoute(self.__WB_MANIFEST);

// Навигации на эти пути не подменяем на index.html — уходят на сервер
const denylist = [
  /^\/api\//,
  /^\/admin/,
  /^\/static\//,
  /^\/media\//,
  /^\/\.well-known\//,
];

registerRoute(
  new NavigationRoute(createHandlerBoundToURL("index.html"), { denylist }),
);

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
