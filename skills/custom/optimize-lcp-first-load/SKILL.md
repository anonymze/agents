---
name: optimize-lcp-first-load
description: Optimize a web app's first load when asked to reduce initial JavaScript, improve Largest Contentful Paint (LCP), or defer heavy route dependencies.
---

Build and serve the app in production mode. For each target route, record the gzipped size of the JavaScript loaded on initial navigation, counting shared chunks once per route. Measure median LCP over several cold loads with the same device, network, and data. Identify the LCP element and what delays it.

Find the largest routes and dependencies. Lazy-load code that can wait until after first paint, keeping the LCP element and its resources on the critical path. Prefetch deferred code on hover or keyboard focus when the user is likely to need it. Keep navigation working without prefetch.

Rebuild and repeat the measurements under the same conditions. Verify direct loads, navigation, and deferred interactions. Show a before/after table by route with gzipped initial JS, LCP, and the change in each. Flag regressions and missing measurements.
