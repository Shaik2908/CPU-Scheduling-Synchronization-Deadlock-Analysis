

from dataclasses import dataclass, field
from typing import List


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int

    start: int = None
    finish: int = None
    waiting: int = None
    turnaround: int = None
    remaining: int = field(default=None)

    def __post_init__(self):
        if self.remaining is None:
            self.remaining = self.burst


def clone(processes: List[Process]) -> List[Process]:
    return [Process(p.pid, p.arrival, p.burst) for p in processes]


def print_results(name: str, processes: List[Process]):
    print(f"--- {name} ---")
    print(f"{'PID':<6}{'Arrival':<10}{'Burst':<8}{'Finish':<8}{'Waiting':<10}{'Turnaround':<12}")
    total_wait = 0
    total_turn = 0
    for p in processes:
        print(f"{p.pid:<6}{p.arrival:<10}{p.burst:<8}{p.finish:<8}{p.waiting:<10}{p.turnaround:<12}")
        total_wait += p.waiting
        total_turn += p.turnaround
    n = len(processes)
    print(f"Average waiting time    = {total_wait / n:.2f}")
    print(f"Average turnaround time = {total_turn / n:.2f}")
    print()


def fcfs(processes: List[Process]) -> List[Process]:
    procs = clone(processes)
    
    procs.sort(key=lambda p: p.arrival)

    time = 0
    for p in procs:
        if time < p.arrival:
            time = p.arrival
        p.start = time
        time += p.burst
        p.finish = time
        p.turnaround = p.finish - p.arrival
        p.waiting = p.turnaround - p.burst
    return procs


def sjf_non_preemptive(processes: List[Process]) -> List[Process]:
    procs = clone(processes)
   
    order_index = {p.pid: i for i, p in enumerate(procs)}

    remaining = list(procs)
    completed = []
    time = 0

    while remaining:
        ready = [p for p in remaining if p.arrival <= time]
        if not ready:
            
            time = min(p.arrival for p in remaining)
            ready = [p for p in remaining if p.arrival <= time]

        
        ready.sort(key=lambda p: (p.burst, p.arrival, order_index[p.pid]))
        chosen = ready[0]

        if time < chosen.arrival:
            time = chosen.arrival
        chosen.start = time
        time += chosen.burst
        chosen.finish = time
        chosen.turnaround = chosen.finish - chosen.arrival
        chosen.waiting = chosen.turnaround - chosen.burst

        remaining.remove(chosen)
        completed.append(chosen)

    completed.sort(key=lambda p: order_index[p.pid])
    return completed


def round_robin(processes: List[Process], quantum: int) -> List[Process]:
    procs = clone(processes)
    order_index = {p.pid: i for i, p in enumerate(procs)}
    
    arrivals = sorted(procs, key=lambda p: (p.arrival, order_index[p.pid]))

    time = 0
    queue: List[Process] = []
    finished = []
    i = 0  
    n = len(arrivals)

    
    def admit_new_arrivals(up_to_time):
        nonlocal i
        while i < n and arrivals[i].arrival <= up_to_time:
            queue.append(arrivals[i])
            i += 1

    admit_new_arrivals(time)
    if not queue and i < n:
        time = arrivals[i].arrival
        admit_new_arrivals(time)

    while queue:
        current = queue.pop(0)
        if time < current.arrival:
            time = current.arrival
        if current.start is None:
            current.start = time

        run_time = min(quantum, current.remaining)
        time += run_time
        current.remaining -= run_time

       
        admit_new_arrivals(time)

        if current.remaining == 0:
            current.finish = time
            current.turnaround = current.finish - current.arrival
            current.waiting = current.turnaround - current.burst
            finished.append(current)
        else:
            queue.append(current)

        if not queue and i < n:
           
            time = max(time, arrivals[i].arrival)
            admit_new_arrivals(time)

    finished.sort(key=lambda p: order_index[p.pid])
    return finished


def main():
    
    dataset = [
        Process("P1", arrival=0, burst=5),
        Process("P2", arrival=1, burst=3),
        Process("P3", arrival=2, burst=8),
        Process("P4", arrival=3, burst=6),
        Process("P5", arrival=4, burst=2),
    ]

    print("Dataset (PID, Arrival, Burst):")
    for p in dataset:
        print(f"  {p.pid}: arrival={p.arrival}, burst={p.burst}")
    print()

    print_results("FCFS", fcfs(dataset))
    print_results("SJF (non-preemptive)", sjf_non_preemptive(dataset))
    print_results("Round Robin (quantum=4)", round_robin(dataset, quantum=4))


if __name__ == "__main__":
    main()
