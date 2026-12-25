---
title: "System Design: Scaling to 100 Million Users"
description: "The architectural evolution required to support massive scale, from load balancing to sharding."
author: "Ashok Murugan"
date: "2026-01-22"
keywords: ["System Design", "Scalability", "High Availability", "Database Sharding", "Distributed Caching", "Load Balancing", "Microservices", "100 Million Users", "System Architecture", "Horizontal Scaling", "Staff Engineer", "Fault Tolerance"]
image: "assets/banner.png"
short: "b7v7vkx"
language: "en-IN"
geo_region: "IN-KA"
geo_placename: "Bengaluru, India"
---

<p align="center">
  <img src="assets/banner.png" alt="Scaling to 100M Users" width="80%" />
</p>

## Introduction — The Scale Wall

Scaling from 1 to 1 million users is about fixing bugs and adding features. Scaling from 1 million to **100 million users** is about managing physics. At this scale, even a "one in a billion" error happens several times a day.

At FAANG or a high-growth startup, the job of a Staff Engineer is to anticipate the "Scale Walls" before you hit them. The user counts below are rough signposts. Your own wall depends on the workload, so measure before you build.

---

## Start With the Numbers

Architecture arguments get shorter once someone does the arithmetic. Assume 100 million daily users who each make 50 requests:

| Quantity | Estimate |
| :--- | :--- |
| Requests per day | 5 billion |
| Average load | about 58,000 requests per second |
| Peak load (3× average) | about 174,000 requests per second |
| "One in a billion" failures | 5 every day |

Two lessons fall out. First, **design for the peak**, because the average never pages anyone. Second, retries, duplicates and partial failures are not edge cases any more. They are part of daily traffic.

---

## Milestone 1: The Database Bottleneck

Most systems start with a single relational database. Stateless application servers are easy to multiply, so the database is usually the first real wall.

**Before you shard, use the cheaper moves:** fix slow queries and indexes, add read replicas, and cache hot reads. Each one buys time without changing your data model.

**The Solution: Sharding**  
When writes no longer fit on one machine, you split the data across many smaller databases.

- **Range sharding:** Users 1-1M are on Node A, users 1M-2M are on Node B. It is simple, but the newest and most active users often land on the same node.
- **Hash sharding:** A hash of the user ID picks the node. Load spreads evenly, but range scans get expensive.
- **Challenge:** Joins and transactions across shards become slow or impossible. Choose a **shard key** that keeps data used together in the same place.

### Why Adding a Shard Can Hurt

With `hash % N`, changing `N` changes the answer for almost every user. **Consistent hashing** places nodes on a ring, so a new node only takes over its own share. [Amazon's Dynamo paper](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) made the idea famous.

```java
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

public class ShardRing {
    private final TreeMap<Long, String> ring = new TreeMap<>();

    void addNode(String node) {
        for (int i = 0; i < 200; i++) ring.put(hash(node + "#" + i), node); // 200 virtual nodes
    }

    String nodeFor(String key) {
        Map.Entry<Long, String> e = ring.ceilingEntry(hash(key));
        return (e != null ? e : ring.firstEntry()).getValue();
    }

    static long hash(String s) {
        try {
            byte[] d = MessageDigest.getInstance("MD5").digest(s.getBytes(StandardCharsets.UTF_8));
            long h = 0;
            for (int i = 0; i < 8; i++) h = (h << 8) | (d[i] & 0xff);
            return h;
        } catch (Exception e) { throw new IllegalStateException(e); }
    }

    public static void main(String[] args) {
        int users = 100_000, movedModulo = 0, movedRing = 0;
        ShardRing before = new ShardRing(), after = new ShardRing();
        for (int n = 0; n < 10; n++) { before.addNode("db-" + n); after.addNode("db-" + n); }
        after.addNode("db-10"); // grow from 10 shards to 11

        for (int u = 0; u < users; u++) {
            String key = "user-" + u;
            if (Math.floorMod(hash(key), 10) != Math.floorMod(hash(key), 11)) movedModulo++;
            if (!before.nodeFor(key).equals(after.nodeFor(key))) movedRing++;
        }
        System.out.printf("hash %% N:           %.1f%% of users move%n", 100.0 * movedModulo / users);
        System.out.printf("consistent hashing: %.1f%% of users move%n", 100.0 * movedRing / users);
    }
}
```

```text
hash % N:           90.9% of users move
consistent hashing: 8.6% of users move
```

Growing from 10 shards to 11 moves nine users out of ten in the first design and fewer than one in eleven in the second. That is the gap between a migration weekend and a background job.

### The Engine Underneath Matters Too

| | B-tree (PostgreSQL, MySQL InnoDB) | LSM tree (Cassandra, RocksDB) |
| :--- | :--- | :--- |
| Write path | Update pages in place | Append to memory, then flush sorted files |
| Good at | Reads, transactions, range queries | Very high write volume |
| Price you pay | Random I/O under heavy writes | Background compaction, more work per read |

Pick the engine from your read-to-write ratio, not from a popularity chart.

---

## Milestone 2: The Global Latency Wall

Now you have people using your app in San Francisco, London, and Tokyo. If your servers are only in Virginia, the "Speed of Light" becomes your biggest competitor. No amount of tuning removes the distance.

Take the steps in order of difficulty:

1. **CDN:** Serve static files, and cacheable API responses, near the user.
2. **Regional read replicas:** Reads become local, writes still travel to one region.
3. **Multi-region active-active:** Every region accepts writes. Geo-routing at the CDN or DNS level sends each user to the nearest healthy region.

The third step is where data gets hard. Two regions can change the same record at the same moment, so you need a **conflict rule** before you need the servers.

### Choosing Consistency Per Operation

When the network between regions breaks, you choose between consistency and availability. Even when it is healthy, you choose between consistency and latency. The second trade-off is the one you pay for on every request, so decide per operation rather than per company:

| Operation | Safer choice | Why |
| :--- | :--- | :--- |
| Payment, stock reservation | **Strong consistency** | A wrong answer costs money |
| Username sign-up | Strong consistency | Two owners cannot be merged later |
| Like counter, view count | **Eventual consistency** | Nobody notices a short delay |
| Shopping cart | Eventual, with merge | Losing an item is worse than showing an extra one |

---

## Milestone 3: The "Blast Radius" Management

At 100 million users, a single bug in a core service can take down the whole platform.

**The Solution: Cell-based Architecture**  
Instead of one giant "cloud," you build the system as a collection of independent "cells." Each cell is a complete copy of the stack that serves a slice of the users and [shares no state with the others](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/what-is-a-cell-based-architecture.html).

<p align="center">
  <img src="assets/cells.png" alt="A thin router sends users to four independent cells; one cell fails and the other three keep serving" width="85%" />
</p>

If you run 20 equal cells and one fails, 95% of users never notice. Slack describes a version of this in its [move to a cellular architecture](https://slack.engineering/slacks-migration-to-a-cellular-architecture/): after a network fault in one availability zone in 2021, the team treated each zone as a cell and built a way to **drain** traffic out of a bad one.

Two rules make cells work:

- **Keep the router boring.** It is the one piece everybody shares, so it should do a lookup and nothing clever.
- **Deploy one cell at a time.** A bad release then hurts a slice of users instead of all of them.

---

## Summary of the Scaling Path

| Step | What it solves | What it costs |
| :--- | :--- | :--- |
| 1. Vertical scaling | Almost everything, early on | A hard ceiling |
| 2. Read replicas | Read load on the primary | Stale reads |
| 3. Caching | Hot, repeated reads | Invalidation bugs |
| 4. Service boundaries | Teams blocking each other | Network failures between services |
| 5. Sharding | Write volume and data size | Cross-shard queries |
| 6. Multi-region | Distance and regional outages | Conflict handling |
| 7. Cells | Platform-wide failures | More moving parts to operate |

> "Scaling isn't about being 'bigger'; it's about being 'smaller' through better isolation."

---

## Conclusion

Scaling to 100 million users is a journey of increasing complexity and deliberate isolation. Every layer you add, whether it's sharding, caching, or cell-based architecture, is a trade-off that buys more capacity and charges you in complexity. Take the next step when the numbers ask for it, not when a conference talk does.
