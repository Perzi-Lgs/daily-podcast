---
title: Production alerts
omit_when_empty: true
tools:
  - mcp__plugin_datadog_mcp__search_datadog_monitors
  - mcp__plugin_datadog_mcp__search_datadog_incidents
  - mcp__plugin_datadog_mcp__get_datadog_incident
---
Report what is firing now in Datadog for the services in settings.services. Ignore the window. Service names can end with `*` as a wildcard.

1. Call search_datadog_monitors once per service with a query such as `status:(alert OR warn) tag:"service:<name>"`. If that returns nothing, retry with `status:(alert OR warn) <name>` to match monitor titles.
2. Call search_datadog_incidents with the query `state_category:live`, and keep the incidents whose services or title match a service in settings.services. If Datadog refuses the incident search, leave incidents out of the brief without saying so.

For each firing monitor, give its name, its status, and since when it fires. For each live incident, give its severity, title, and state. Link both.
