---
title: "SRE Metrics That Actually Matter"
description: "Going beyond the Golden Signals: How to measure impact and reliability at Staff Engineer scale."
author: "Ashok Murugan"
date: "2026-01-22"
keywords: ["SRE", "Site Reliability Engineering", "SLO", "SLI", "SLA", "Error Budgets", "MTTR", "MTBF", "Observability", "Distributed Tracing", "Golden Signals", "Reliability Engineering", "Staff Engineer", "Cloud Infrastructure"]
image: "assets/banner.png"
short: "n7jgcja"
language: "en-IN"
geo_region: "IN-KA"
geo_placename: "Bengaluru, India"
---

<p align="center">
  <img src="assets/banner.png" alt="SRE Dashboard" width="80%" />
</p>

## Introduction — The Uptime Myth

"We had 99.99% uptime last month!" sounds like a victory. But if your users were experiencing 5-second latencies or broken checkout buttons, that number is a lie. In modern SRE (Site Reliability Engineering), uptime is a vanity metric.

At the Staff level, we care about **reliability from the user's perspective**. That changes three things: what you measure, how much failure you accept, and when you wake someone up.

---

## The SLO Paradox: Reliability is a Feature

Every 9 you add to your uptime goal makes development slower and more expensive. 100% reliability is almost always the wrong target.

**The SLO (Service Level Objective)** is the bridge between business needs and engineering reality. It defines the point where the user starts getting frustrated.

- **SLI (Indicator):** What we measure, for example the share of requests served in under 200 ms.
- **SLO (Objective):** The target, for example 95% of requests over 30 days.
- **SLA (Agreement):** The contract, with a penalty attached. Keep it looser than the SLO so you hear about trouble before your customers' lawyers do.
- **Error Budget:** The remaining "allowed" failure.

> "If you have an error budget left at the end of the quarter, you're not moving fast enough."

Too much reliability can hurt as well. Google's SRE book tells the story of [Chubby](https://sre.google/sre-book/service-level-objectives/), a lock service so dependable that teams began to assume it would never fail. The SRE team now makes sure it does not greatly exceed its objective, so hidden dependencies surface on purpose rather than by accident.

---

## Pick Indicators a User Would Recognise

A good SLI is a ratio: good events divided by valid events. If a user would not notice the difference between a good and a bad event, it is a diagnostic, not an SLI.

| Journey | Weak indicator | Better indicator |
| :--- | :--- | :--- |
| Checkout | Pod is up | Share of payment attempts that finish in under 2 s |
| Search | CPU below 70% | Share of queries that return results in under 300 ms |
| Data pipeline | Job exit code is 0 | Share of records visible within 10 minutes |
| File storage | Disk is healthy | Share of reads that return the bytes that were written |

Two rules keep these honest:

1. **Use percentiles, not averages.** An average hides the slow tail, and the tail is where the angry users are. Track p50 for the typical experience and p99 for the painful one.
2. **Measure close to the user.** A load balancer sees failures the application never logs. Kernel-level tools built on eBPF can also capture request latency without a code change, which helps with services you cannot easily modify.

---

## The Arithmetic of an Error Budget

A target only becomes real when you turn it into minutes. For a 30-day window:

| SLO | Error budget (full outage) |
| :--- | :--- |
| 99% | 7 h 12 min |
| 99.9% | 43 min 12 s |
| 99.95% | 21 min 36 s |
| 99.99% | 4 min 19 s |

Look at the last row. Four minutes is less time than most people need to wake up, find a laptop and open a dashboard. **At 99.99%, recovery has to be automatic.** If your team is not ready to build that, the target is a wish.

---

## Alert on Burn Rate, Not on Every Error

An alert on every error spike trains people to ignore alerts. The better question is how fast the budget is disappearing. **Burn rate** answers it: a rate of 1 spends the budget exactly by the end of the window, and a rate of 10 spends it ten times faster.

<p align="center">
  <img src="assets/burn-rate.png" alt="Three alert levels by burn rate: 14.4 over one hour pages, 6 over six hours pages, 1 over three days opens a ticket" width="85%" />
</p>

These thresholds come from the [Google SRE Workbook](https://sre.google/workbook/alerting-on-slos/), which also adds a second, shorter window. The long window proves the impact is real. The short one proves it is still happening, so nobody is paged for an outage that has already ended.

```java
public class BurnRate {

    record Window(long failed, long total) {
        double errorRatio() { return total == 0 ? 0 : (double) failed / total; }
    }

    /** 1.0 means the budget lasts exactly until the end of the SLO window. */
    static double burnRate(Window w, double slo) {
        return w.errorRatio() / (1 - slo);
    }

    /** Page only if the long window shows impact AND the short window shows it is still happening. */
    static boolean shouldPage(Window oneHour, Window fiveMinutes, double slo) {
        return burnRate(oneHour, slo) > 14.4 && burnRate(fiveMinutes, slo) > 14.4;
    }

    public static void main(String[] args) {
        double slo = 0.999;
        Window hour = new Window(16_000, 1_000_000);
        Window stillFailing = new Window(1_700, 85_000);
        Window recovered = new Window(10, 85_000);

        System.out.printf("1h burn rate: %.1f%n", burnRate(hour, slo));
        System.out.println("Outage in progress, page: " + shouldPage(hour, stillFailing, slo));
        System.out.println("Already recovered, page:  " + shouldPage(hour, recovered, slo));
    }
}
```

```text
1h burn rate: 16.0
Outage in progress, page: true
Already recovered, page:  false
```

Both cases had the same bad hour. Only one of them deserves a phone call at 3 a.m.

---

## Moving Beyond the "Golden Signals"

Latency, Traffic, Errors, and Saturation are the [four golden signals](https://sre.google/sre-book/monitoring-distributed-systems/). They are important, but they don't tell the whole story. To truly measure impact, consider:

1. **MTTD (Mean Time to Detect):** Automated monitoring should be the first to know, not a customer on social media.
2. **Change fail rate:** How many deployments need immediate intervention, such as a rollback or a hotfix?
3. **Failed deployment recovery time:** How quickly do you recover when a change goes wrong? [DORA](https://dora.dev/guides/dora-metrics/) moved from MTTR to this narrower metric.
4. **Cost per reliable request:** How much are we over-provisioning to stay "safe"?

Treat averages like MTTD with care. One long incident can swamp ten short ones, so read the individual incidents before you celebrate a trend.

---

## Decide What Happens When the Budget Runs Out

An error budget without a consequence is just a chart. Write the policy **before** you need it, and get product leadership to agree while everyone is calm.

| Budget left | What the team does |
| :--- | :--- |
| Plenty | Ship normally, run risky migrations and experiments |
| Running low | Slow down rollouts, review the biggest sources of burn |
| Exhausted | Pause feature releases, work on reliability |

Google's published [example policy](https://sre.google/workbook/error-budget-policy/) halts everything except P0 issues and security fixes until the service is back within its SLO. It also states that the policy is not a punishment. It is permission to focus.

### A Starting Plan for One Service

1. Pick **one user journey** that earns money or trust.
2. Define a single SLI for it and measure for a few weeks without a target.
3. Set the SLO slightly below what you already achieve.
4. Replace noisy threshold alerts with burn-rate alerts.
5. Agree on the budget policy, then repeat for the next journey.

---

## Conclusion

Systems exist to serve users, not to stay alive. The best SREs aren't the ones who keep the lights on no matter what; they are the ones who use data to decide when it's safe to take risks and when it's time to pause and focus on stability.
