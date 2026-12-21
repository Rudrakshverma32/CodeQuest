# CodeQuest · Operating Systems

## Operating Systems mastery checklist and systems lab

### Start from zero

A CPU executes instructions. RAM holds the instructions and data currently in use. Persistent storage keeps a program after shutdown. Launching the same program twice normally creates two processes. An operating system decides who runs next, where each process can read or write and how devices are shared. Begin with Learn → Operating Systems → User space and kernel space.

### How to use the labs

Read the rule, write the output prediction on paper and then implement the related exercise in Python. Trace one tick or one reference at a time. The prediction checks one step. The lab asks you to solve the more general problem. Record the smallest input that broke your solution.

### Chapters 1–3 · CPU time

Draw a horizontal time axis and mark every arrival. At each scheduling decision write the ready queue before choosing a process. Record first start and final completion separately. Compare FCFS, shortest job first and round robin on the same jobs. Keep an idle segment whenever no job is ready.

### Chapters 4–5 · Concurrency

Give each thread a column and write reads separately from writes. Identify which sequence must be atomic. For a wait-for diagram draw an arrow from waiter to holder. For a safety question write available resources, allocated resources and remaining claims separately. Never infer a current deadlock solely from an unsafe maximum claim.

### Chapters 6–8 · Memory

First label bytes, pages and frames. Divide a logical address by page size. Replace the quotient through the page table and keep the remainder. A page fault is different from a CPU cache miss or a TLB miss. Start each replacement experiment with empty frames and mark every hit before updating order.

### Chapters 9–10 · Files and devices

Trace a file from name to inode to data block. Count allocated bytes separately from useful bytes. Follow a disk head one request at a time. To test durability, mark the last committed journal record and recover without relying on work that was only in memory.

### Chapters 11–12 · Experiments

Use the live simulator below or open index.html from the standalone project. Each job has an arrival time and a sequence of page labels. Start with the quantum example, then increase the quantum to three. Predict how long B waits and how many hits occur. Use the FIFO example with three and then four frames.

### Workshop

Choose Scheduler and memory lab and select main.py. Run with blank input for the reference demonstration. Implement schedule and pages in practice.py and use CHECK as input. Copy the simulator's Workshop input to rerun any trace in Python. Prefix it with CHECK and a space to use your own code.

### Scope

This course covers undergraduate OS principles and advanced models. The deterministic simulator uses one CPU, zero switch cost and shared page labels. A fault does not delay execution. Kernel programming, real-time guarantees, actual device benchmarks and administration of live systems require separate practice.

## Operating Systems worked numericals

### 1 · Draw the queue

Use RR 2 3 LRU 0:ABAC 1:BC 4:AD. The jobs A, B and C have bursts of 4, 2 and 2. At tick 0 only A is ready. B arrives during A's slice. At tick 2 the ready order is B then A. B finishes at 4, when C arrives behind A. A finishes at 6 and C runs to 8. The timeline is AABBAACC. A tick labelled 3 covers the interval from 3 up to 4.

### 2 · Calculate metrics

Finish minus arrival gives turnaround of 6, 3 and 4. Subtract bursts to obtain waiting times 2, 1 and 2. Their mean is 5/3 or 1.67 ticks. First starts are 0, 2 and 6, so responses are 0, 1 and 2. A responds immediately but still waits two ticks after preemption.

### 3 · Connect the CPU and memory

Read the next page of the job that owns each tick. The merged stream is ABBCACAD. In three LRU frames, ordered from least to most recent, the successive states are A, AB, AB, ABC, BCA, BAC, BCA and CAD. The two B accesses at ticks 1 and 2 come from different jobs but identify the same shared page. Faults occur at ticks 0, 1, 3 and 7.

### 4 · Change one variable

With 0:AAA 0:BBB, one frame and quantum one, the CPU alternates ABABAB. All six accesses fault. With quantum three, AAABBB causes only two faults. B's response delay rises from one to three. The result demonstrates a tradeoff in this model. A system that blocks on a miss could choose a different next job.

### 5 · Translate an address

A 1 KiB page contains 1024 bytes. Logical address 2500 is page 2 with offset 452, since 2500 equals 2 × 1024 + 452. If page 2 maps to frame 7, the physical address is 7 × 1024 + 452 = 7620. If the page is absent, stop before computing a physical address.

### 6 · Banker's safety test

Available resources are (0,1). P holds (1,0) and may need (0,1). Q holds (0,1) and may need (1,0). P can finish first and release its allocation, making work (1,1). Q can then finish, leaving (1,2). Starting with (0,0) leaves neither claim feasible. This describes safety under maximum claims.

### 7 · Disk scheduling

Start at 50 and service 20, 80 and 60. Arrival order gives 30 + 60 + 20 = 110 tracks. LOOK upward visits 60, 80 and 20 for 10 + 20 + 60 = 90. This numerical omits seek acceleration, rotation, controller queues and transfer time.

### 8 · Ten-mark answer practice

Explain a scheduling algorithm in two sentences, list its assumptions, draw a labelled timeline and give a table of arrival, burst, start and finish. Show waiting and turnaround formulas, substitute the values and conclude with one benefit and one limitation. Use the worked example only after attempting the calculation independently.

## Operating Systems independent challenges

### Process traces

1. Give an example of a mode change without a process switch. 2. Trace DBWDPDE from Ready. 3. Count owner changes in AAABBCCAA and add two ticks per change.

### Scheduling

4. Schedule bursts 7, 2 and 4 at zero using FCFS and SJF. 5. Calculate average waiting in both. 6. Run RR with quantum 2 and explain when the shortest job finishes.

### Synchronization

7. Show two valid schedules for two increments giving different totals. 8. Trace WWSWS from one permit. 9. Explain why a blocking pipe reader can wait after the original writer exits.

### Deadlock

10. Draw edges AB, BC, CA and DA. Separate cycle members from dependents. 11. Propose a consistent order for three locks. 12. Rework the safety example if Q additionally requires a second unit of A.

### Memory allocation

13. Allocate 6 bytes to holes 4, 10, 6 using first fit and best fit. 14. Calculate unused bytes for objects of sizes 1, 4 and 5 in four-byte units. 15. Find the offset for address 4095 in a 1 KiB page.

### Virtual memory

16. Price a flat table with 24-bit addresses, 4 KiB pages and four-byte entries. 17. Calculate average access for a 5 ns lookup, 80 ns memory and 95 percent hits in the serial single-level model. 18. Trace ABACA in two frames for FIFO and LRU.

### Storage

19. Calculate dense allocation for 8193 bytes using 4096-byte blocks. 20. Trace head movement from 40 through 10, 70 and 50 using upward LOOK. 21. Recover initial value 3 after W5 C W8 A W9.

### Multicore

22. Find ideal speedup with one-quarter serial work and three cores. 23. Compare writes at byte addresses 63 and 64 for 64-byte lines. 24. Allocate jobs 8, 3, 3 and 1 to two cores with least-loaded placement.

### Experiments

25. Explain the fault difference in the FIFO anomaly preset. 26. Give two traces with equal per-job service but different response time. 27. Add one idle interval to a workload and predict whether page order must change.

### Selected answers

2. Exited. 3. Three changes, six overhead ticks. 5. FCFS gives 16/3 and SJF gives 8/3. 6. The two-tick job finishes at 4. 8. Zero free and zero waiting. 10. A, B and C form the cycle. D depends on A. 12. Unsafe under the stated claims. 14. Six bytes. 15. 1023. 16. 16,384 bytes. 17. 89 ns. 18. FIFO gives four faults and LRU three. 19. Three blocks. 20. 90 tracks. 21. Five. 22. Twofold. 23. Different lines. 24. Loads of eight and seven. 25. Three frames give nine faults and four give ten.

## Operating Systems assessment briefs

### Checkpoint 1 · A fair schedule

Compare FCFS, SJF and round robin on one long and three short jobs. Include one arrival at a quantum boundary. Submit three timelines, response and waiting totals, and a reason why the policy with the lowest mean wait might still disappoint one user.

### Checkpoint 2 · Resource safety

Model three processes and two resource types. Provide one safe state with a complete finishing sequence and one unsafe state. Show how a request changes both available and remaining resources. Explain when an unsafe state is already a deadlock.

### Checkpoint 3 · Memory and files

Translate three addresses including one absent page. Compare LRU and FIFO on the resident reference stream. Explain how an eviction of a dirty page differs from dropping a clean one. Compute required blocks if the dirty contents are saved to a dense file.

### Final 1 · Scheduler and memory lab

Implement both functions in practice.py independently. Pass CHECK. Compare at least three traces against the interactive version. Include idle time, a same-tick arrival and repeated page hits. State one invariant per algorithm and provide a test that fails when the invariant is deliberately broken.

### Final 2 · Add blocking

Extend a copy of the project. Block the running job on each missing page for two ticks, then return it to Ready. Define whether the access is retried and when a frame becomes resident. Test two jobs faulting on the same page. Separate ready waiting from blocked time and compare your schedule with the zero-delay baseline.

### Self-assessment · 20 points

Award four points each for a precise model, correct CPU decisions, correct page history, independent failure tests and clear tradeoff analysis. Fix any job that runs before arrival, any missing service tick or any frame count above capacity before claiming completion.
