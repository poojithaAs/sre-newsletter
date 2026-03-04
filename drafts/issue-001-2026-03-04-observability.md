---
issue: 1
topic: Observability
angle: When your monitors go blind during the outage
date_generated: 2026-03-04
status: draft
platform: LinkedIn Newsletter
---

**Issue #1 — SRE Realities**

Your monitoring system just sent you a "all systems green" alert.
Meanwhile, your users are tweeting that everything is broken.

This is not a hypothetical. This happened to AWS, Meta, and it will happen to you if you are not careful.

---

**The blind spots hiding in your monitoring stack**

In October 2021, Meta had one of the biggest outages in internet history. Facebook, Instagram, WhatsApp — all down for 6 hours.

But here is the part that does not get talked about enough: their monitoring was also down.

Why? Because their monitoring system ran on the same internal network that was broken. So when the network died, the dashboards died too. Engineers had to physically drive to data centers because they had zero visibility.

Think of it like this — imagine your smoke detector is plugged into the same circuit as the stove. When the stove catches fire and trips the breaker, the smoke detector goes off too. You are now fighting a fire in the dark.

Meta is not unique here. In November 2020, AWS had a major Kinesis outage. CloudWatch (their monitoring service) also got impacted. Alarms that should have fired simply did not. Customers using CloudWatch as their only alert system were completely blind.

---

**What this actually means for your stack**

Observability (the ability to understand what your system is doing from the outside) has a silent enemy: **shared fate**.

When your monitoring infrastructure depends on the same database, network, or service as your production system, they fail together.

This is the #1 gap I see in most platform setups:
- Metrics stored in the same cluster being monitored ❌
- Alerting webhooks hitting the same region that's down ❌
- Status pages hosted on infra that shares the outage ❌

---

**Three things you can do this week**

**1. Run an out-of-band check.**
Pick your most critical alert. Ask: "If the thing this alert monitors is completely down, can this alert still fire?" If the answer is no, you have a shared-fate problem.

**2. Use an independent synthetic heartbeat.**
A simple external ping (Pingdom, Better Uptime, or even a Cloudflare Worker) that checks your service from outside your own infrastructure can catch what your internal monitoring misses.

**3. Separate your metrics storage.**
Your observability stack (Prometheus, Datadog, Grafana) should ideally live in a different region or account than your production workload. Not always possible, but worth planning for.

---

**One tool worth trying this week**

**OpenTelemetry** — the open standard for collecting metrics, traces, and logs. The reason it matters: it keeps your instrumentation vendor-neutral so if your observability vendor has an outage, you can switch without re-instrumenting your entire codebase.

Start here: [opentelemetry.io/docs/getting-started](https://opentelemetry.io/docs/getting-started)

---

Real-world SRE is not about perfect systems. It is about knowing what is broken before your users tell you.

The teams that do observability well are not smarter — they just stopped trusting that their monitors will always be there when they need them.

**What has caught you off guard in your own monitoring setup? I would love to hear in the comments.**

---

*SRE Realities drops every Sunday, Tuesday, and Thursday — plain-language lessons from real incidents.*

--- Draft generated 2026-03-04 | Review before posting ---
