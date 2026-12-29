# parse5 advisory review — December 22, 2026

[GHSA-wp8c-jm64-5g84](https://github.com/advisories/GHSA-wp8c-jm64-5g84) describes a high severity denial of service when parse5 handles malformed surrogate input. It affects the versions 7.3.0 and 8.0.1 in the deployed native lock; 8.1.1 is the first patched version. This is a real affected-version match, not a false advisory.

The native lock places 8.0.1 under root `jsdom` development dependencies and 7.3.0 under `cheerio` in the `bin` importer. The only first-party Cheerio import is `bin/flair/generate.ts`, an offline flair generator. The serving adapter lock has no parse5, the active release has no installed parse5 package, and none of the serving gateway, app, WebSocket or adapter service commands invokes the flair generator. We found no public request path that passes user HTML into parse5 on this server.

For the currently deployed release, the advisory is **not applicable to the serving runtime**. Keep the affected lock versions visible in raw scan data and require the exact release/native identities, package versions and advisory digest before OpenClaw clears this reviewed match. A changed dependency path or advisory must reopen it. Upgrade the build dependency through a normal upstream sync when compatible; no separate service outage is warranted for this finding.
