# CPU Scheduling, Synchronization & Deadlock Analysis

This repository contains:
- `scheduler.py` — FCFS, non-preemptive SJF, and Round Robin scheduling simulator
- `sync_demo.py` — a guaranteed-deterministic race condition, then a lock-based fix
- This README, covering tie-breaking rules, the priority-aging trace, and the deadlock analysis

Run `python3 scheduler.py` and `python3 sync_demo.py` directly to reproduce all output shown below.

---

## 1. Scheduling Simulator

### Dataset used (5 processes, in definition order)

| PID | Arrival | Burst |
|-----|---------|-------|
| P1  | 0       | 5     |
| P2  | 1       | 3     |
| P3  | 2       | 8     |
| P4  | 3       | 6     |
| P5  | 4       | 2     |

### Tie-breaking and ordering rules (deterministic, stated up front)
- If two or more processes share the same arrival time, they are ordered by their **input/definition order** (their listed PID order) as the tiebreak.
- **SJF:** if two ready processes have equal burst time, the tie is broken first by **arrival time**, then by **definition order**.
- **Round Robin:** when a process is preempted at the end of its quantum, any processes that **arrived during that quantum** are enqueued first, and the just-preempted process is enqueued **after** them, at the back of the ready queue.

### Results

**FCFS** (average waiting time = 8.20, average turnaround time = 13.00):

| PID | Arrival | Burst | Finish | Waiting | Turnaround |
|-----|---------|-------|--------|---------|------------|
| P1  | 0       | 5     | 5      | 0       | 5          |
| P2  | 1       | 3     | 8      | 4       | 7          |
| P3  | 2       | 8     | 16     | 6       | 14         |
| P4  | 3       | 6     | 22     | 13      | 19         |
| P5  | 4       | 2     | 24     | 18      | 20         |

**SJF, non-preemptive** (average waiting time = 5.60, average turnaround time = 10.40):

| PID | Arrival | Burst | Finish | Waiting | Turnaround |
|-----|---------|-------|--------|---------|------------|
| P1  | 0       | 5     | 5      | 0       | 5          |
| P2  | 1       | 3     | 10     | 6       | 9          |
| P3  | 2       | 8     | 24     | 14      | 22         |
| P4  | 3       | 6     | 16     | 7       | 13         |
| P5  | 4       | 2     | 7      | 1       | 3          |

**Round Robin, quantum = 4** (average waiting time = 10.80, average turnaround time = 15.60):

| PID | Arrival | Burst | Finish | Waiting | Turnaround |
|-----|---------|-------|--------|---------|------------|
| P1  | 0       | 5     | 18     | 13      | 18         |
| P2  | 1       | 3     | 7      | 3       | 6          |
| P3  | 2       | 8     | 22     | 12      | 20         |
| P4  | 3       | 6     | 24     | 15      | 21         |
| P5  | 4       | 2     | 17     | 11      | 13         |

SJF gives the lowest average waiting/turnaround time on this dataset, as expected, since it always favors the shortest available job; Round Robin trades that optimality for fairness (no process waits an unbounded amount of time behind one long job).

---

## 2. Priority Scheduling with Aging

**Convention used throughout:** a **higher numeric priority value means higher scheduling priority** (e.g., priority 5 is scheduled before priority 1).

### Starvation scenario (continuing-arrivals assumption)

Consider `P_low`, priority **1**, burst 10, arriving at t=0. Assume new higher-priority processes (priority **5**) continue to arrive every 5 time units for the entire 50-unit trace window (t = 1, 6, 11, 16, 21, 26, 31, 36, 41, 46, ...) and each new arrival occupies the CPU for its own burst before the next one is ready — i.e., there is **always** a priority-5 process ready to run whenever `P_low` might otherwise be scheduled. Because the process set is *not* fixed/finite — new higher-priority arrivals keep appearing indefinitely — a plain (non-aging) priority scheduler would **never** schedule `P_low` within this window: at every decision point, some priority-5 process is ready and 5 > 1.

**Without aging, `P_low` is the process that would starve.**

### Applying aging

Rule: for every **10 time units** `P_low` spends waiting, its priority is incremented (raised) by 1. Ties between `P_low` and an equal-priority new arrival are broken in favor of whichever process has been waiting longer (this rewards the aged process and is what actually resolves the starvation once priorities become equal).

| Time | P_low's Priority (after aging) | Competing New Arrival's Priority | Process Scheduled |
|------|----------------------------------|-----------------------------------|--------------------|
| 0    | 1                                | – (none yet)                      | P_low starts (no competitor yet) |
| 1    | 1                                | 5 (new arrival)                   | New arrival (5 > 1) |
| 10   | 2 (aged: waited 10 units)         | 5 (new arrival)                   | New arrival (5 > 2) |
| 20   | 3 (aged again)                    | 5 (new arrival)                   | New arrival (5 > 3) |
| 30   | 4 (aged again)                    | 5 (new arrival)                   | New arrival (5 > 4) |
| 40   | 5 (aged again — now tied)         | 5 (new arrival)                   | **P_low** (tie broken in favor of longest-waiting process) |
| 50   | 6 (if P_low had not yet run)      | 5                                 | P_low (priority now strictly exceeds new arrivals) |

By t=40, aging has raised `P_low`'s priority from 1 to 5, matching the continuously-arriving competitors, and the longest-waiting tiebreak finally lets it run — resolving the starvation that an unaged priority scheduler would never resolve within this window.

---

## 3. Synchronization Fix

### Unsynchronized version (`sync_demo.py :: run_unsynchronized_demo`)
Both threads run `INCREMENTS_PER_THREAD = 100_000` iterations. Each iteration is split into an explicit **read** step, a rendezvous at a shared `threading.Barrier(2)`, and a **write** step. Because `threading.Barrier(2)` requires both threads to arrive before either is released, neither thread can perform its write until **both** threads have completed their read of the *same* pre-update value — so every single iteration deterministically loses exactly one increment (200,000 expected → 100,000 actual, every run, verified across multiple runs).

```
--- Unsynchronized run (race condition forced via Barrier) ---
Expected total: 200000
Actual total:   100000
Lost increments: 100000
Result: INCORRECT as expected (race condition demonstrated)
```

### Synchronized version (`sync_demo.py :: run_synchronized_demo`)
The same two threads now wrap the read-modify-write in a `threading.Lock` (a binary semaphore: `acquire()` = wait, `release()` = signal), making the critical section atomic. The `Barrier` is **removed entirely** in this version — keeping it would deadlock, since one thread would acquire the lock, read, and then block at the barrier waiting for a second thread that can never reach the barrier because it cannot acquire the same lock first. With only the lock providing exclusion, the counter is correct on every run:

```
--- Synchronized run (Lock / binary semaphore around read-modify-write) ---
Expected total: 200000
Actual total:   200000
Result: CORRECT
```

---

## 4. Deadlock Analysis

### Scenario
CampusConnect's backend has three concurrent request-handling processes — **P1** (a report-generation job), **P2** (a grade-update job), and **P3** (a login-audit job) — contending for three exclusive resources: **R1** = a database connection, **R2** = a file lock (on an export file), **R3** = a cache lock (on a shared course-data cache entry).

Allocation/request state:
- P1 currently holds R1 and is requesting R2.
- P2 currently holds R2 and is requesting R3.
- P3 currently holds R3 and is requesting R1.

**Resource allocation graph (directed edges):**
```
R1 -> P1   (allocated)
P1 -> R2   (requested)
R2 -> P2   (allocated)
P2 -> R3   (requested)
R3 -> P3   (allocated)
P3 -> R1   (requested)
```

### The four necessary conditions, mapped to this scenario
1. **Mutual exclusion:** each of R1 (a single database connection), R2 (a file lock), and R3 (a cache lock) can be held by only one process at a time, so no two processes can simultaneously hold the same resource.
2. **Hold-and-wait:** every process holds one resource while blocked waiting for another — e.g., P1 holds R1 and is simultaneously waiting on R2, without releasing R1 first.
3. **No preemption:** none of R1, R2, or R3 can be forcibly taken from the process holding it; each is only released voluntarily when its holder finishes and closes/unlocks it.
4. **Circular wait:** the requests form a cycle — P1 waits on a resource (R2) held by P2, P2 waits on a resource (R3) held by P3, and P3 waits on a resource (R1) held by P1, closing the loop back to P1.

### Breaking the cycle
Removing the single edge **`P3 -> R1`** (i.e., changing P3 so it does not request R1 while still holding R3 — for example, if P3 released R3 before requesting R1, or simply never needed R1) breaks the circular wait: P1 would still wait on P2, and P2 would still wait on P3, but P3 would no longer be waiting on anything held by P1, so the chain would no longer loop back on itself.

### Prevention strategy
**Impose resource ordering** would have prevented this scenario: if all processes were required to request R1, R2, and R3 in a single fixed global order (e.g., always R1 before R2 before R3), then P3 — which already holds R3 — would never be permitted to go on and request R1 (a lower-ordered resource), which is exactly the request that closes the cycle.

**Limitation:** imposing a strict global resource-ordering convention requires every part of the codebase (and every developer who ever touches resource-acquisition code) to consistently follow that ordering, which is easy to violate accidentally as the system grows, and it can force processes to acquire resources earlier than they actually need them (holding R1 while waiting to need R3 later), reducing concurrency and increasing the length of time resources stay locked.
