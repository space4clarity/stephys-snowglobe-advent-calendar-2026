const CACHE_NAME = "stephys-snowglobe-advent-2026-v2";

const PRECACHE_ASSETS = [
  "./",
  "./index.html",
  "./advent_calendar.html",
  "./manifest.webmanifest",
  "./manifest.json",
  "./favicon.ico",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-512.png",
  "./icons/apple-touch-icon.png",
  "./gifs/day01_cozy_cabin.gif",
  "./gifs/day02_aurora_igloo.gif",
  "./gifs/day03_winter_train.gif",
  "./gifs/day04_lighthouse.gif",
  "./gifs/day05_gingerbread.gif",
  "./gifs/day06_observatory.gif",
  "./gifs/day07_ice_skater.gif",
  "./gifs/day08_town_square.gif",
  "./gifs/day09_windmill.gif",
  "./gifs/day10_reindeer_forest.gif",
  "./gifs/day11_alpine_gondola.gif",
  "./gifs/day12_santas_sleigh.gif",
  "./sheets/day01_cozy_cabin_sheet.png",
  "./sheets/day02_aurora_igloo_sheet.png",
  "./sheets/day03_winter_train_sheet.png",
  "./sheets/day04_lighthouse_sheet.png",
  "./sheets/day05_gingerbread_sheet.png",
  "./sheets/day06_observatory_sheet.png",
  "./sheets/day07_ice_skater_sheet.png",
  "./sheets/day08_town_square_sheet.png",
  "./sheets/day09_windmill_sheet.png",
  "./sheets/day10_reindeer_forest_sheet.png",
  "./sheets/day11_alpine_gondola_sheet.png",
  "./sheets/day12_santas_sleigh_sheet.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key !== CACHE_NAME)
          .map((key) => caches.delete(key))
      )
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  event.respondWith(
    caches.match(event.request).then((cached) => {
      if (cached) return cached;
      return fetch(event.request)
        .then((response) => {
          if (!response || response.status !== 200 || response.type !== "basic") {
            return response;
          }
          const copy = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
          return response;
        })
        .catch(() => caches.match("./index.html"));
    })
  );
});
