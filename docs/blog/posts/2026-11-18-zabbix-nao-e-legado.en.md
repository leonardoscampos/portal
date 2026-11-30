---
date: 2026-11-18
authors:
  - leonardoscampos
categories:
  - Observability
tags:
  - zabbix
  - prometheus
  - monitoring
  - multi-cloud
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="observability">Observability</span>
    <span class="post-read">18 Nov 2026 · 6 min read</span>
  </div>
  <h1 class="post-title">Zabbix is not legacy</h1>
  <p class="post-lead">Every time I set up observability over a heterogeneous estate, the conversation opens with someone suggesting we replace Zabbix with Prometheus. The swap almost always solves half the problem and creates the other half.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infrastructure · DevOps · SRE</span>
  </div>
</div>

This is not a nostalgic defense. Prometheus is better at almost everything involving modern applications on Kubernetes: dimensional model, PromQL, service discovery, ecosystem. If your estate is cloud-native end to end, use Prometheus and skip the rest.

The problem is that **most real estates are not cloud-native end to end**.

<!-- more -->

## What the pull model assumes

Prometheus works by scraping HTTP endpoints. That embeds three assumptions:

- the target **exposes** metrics in an open format
- the target is **reachable** by the server, over the network
- the target lives long enough to be discovered and scraped

Inside a cluster, all three hold. Outside it, not always.

A vendor storage array that only speaks SNMP does not expose `/metrics`. A network appliance behind NAT is not reachable. A switch, a UPS, a physical server in a remote datacenter, a ten-year-old Oracle database — none of those will grow an exporter because you want one.

There is an exporter for nearly everything, true. But then you traded "one agent that collects" for "twelve exporters you host, patch and monitor". The exporter becomes infrastructure, and infrastructure that goes down unnoticed.

## Where Zabbix still wins

| Situation | Why |
|---|---|
| **SNMP and IPMI** | First-class support, not an adaptation |
| **Target behind NAT** | The agent in active mode reverses the connection direction |
| **Heterogeneous estate** | One system covers switch, VM, appliance and database |
| **Low-level discovery** | Network interfaces and filesystems appear on their own |
| **Inventory** | Born from the collection, not a second system |

The last point is underrated. In an audit, "how many hosts exist and what runs on them" is a frequent question, and in Prometheus it has no owner.

## Where Prometheus wins, by a wide margin

Application metrics. Latency per route, error rate per version, saturation per pod. The dimensional model makes slicing by label trivial, and Zabbix has no good answer for that — an item per host is not the same thing as a time series with cardinality.

SLO-based alerting too. Rate queries over a window, error budget burn rate, recording rules — PromQL does all of that and Zabbix does it badly.

## What I actually do

Both, with a declared boundary.

```text
Zabbix        →  infrastructure: host, network, appliance, database, certificates
Prometheus    →  application: latency, errors, saturation, SLO
Grafana       →  one pane, both sources side by side
Alertmanager  →  one alert route, whatever the origin
```

The boundary matters more than the choice. The mistake I see most often is not picking the wrong tool — it is running both **without agreeing who covers what**, then discovering during an incident that nobody covered the node's disk.

## The hidden cost of custom templates

The part nobody mentions when recommending Zabbix: stock templates cover the generic. The specific, you write.

I have built templates for things that had nothing ready, and the work is not in the collection — it is in deciding **what counts as a signal**. A video stream has metrics that only make sense in its context, and no generic template will know that a bitrate dropping for three consecutive intervals matters more than CPU at 80%.

That work does not disappear when you switch tools. It only changes syntax.

## The summary

Zabbix is not legacy. It is an infrastructure tool in a world that started talking about applications.

If your question is "why did latency rise after the deploy", Prometheus. If it is "will that storage array's disk fill up over the weekend", Zabbix. If you have both questions — and nearly every real estate does — the answer is both tools, with the boundary written somewhere other than one person's head.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#zabbix</span>
    <span class="post-tag">#prometheus</span>
    <span class="post-tag">#monitoring</span>
    <span class="post-tag">#multi-cloud</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; All posts</a>
    <a href="../../../domains/monitoring/">Observability reference &#8594;</a>
  </div>
</div>
