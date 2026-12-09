# Prior art for §336, read 2026-12-09

The sources behind [§336 (nife grows with the hardware)](../0336-nife-grows-with-the-hardware.md),
read 2026-12-09. The main page is complete without it. Each line names what the source says and
where. A line marked *recalled* was not read this time.

Source paths are relative to each project's main branch on GitHub: `freebsd/freebsd-src`,
`NetBSD/src`, `DragonFlyBSD/DragonFlyBSD`, `openbsd/src`, `torvalds/linux` and `seL4/seL4`.

## FreeBSD, the model

FreeBSD is the strongest BSD on this subject: it runs on the largest x86_64 and arm64 servers of
the three, and it is the only one with memory-domain policies a program can choose.

### How the processor bound grew

- `MAXCPU` is 1024 on amd64 and arm64 (`sys/amd64/include/param.h`,
  `sys/arm64/include/param.h`) and a kernel configuration option (`sys/conf/options`,
  since commit 68b739cd6f5a, 2011).
- On amd64 it was 16 in 2005, 32 in 2008, 64 in 2011, 256 in 2014 and 1024 in 2023. The 2011 step
  retired `cpumask_t`, a one-word mask, for a bitset (786ef92b7b0c). The 2014 commit notes that
  past 255 processors need x2APIC (64d6de263bdd).
- The 2023 commit (9051987e40c5, PR 269572) names the cost of a large bound: arrays sized by
  `MAXCPU` bloat small machines, and the commit widened processor indexes stored in a `u_char`. It
  moved per-processor callout state into dynamic per-processor storage first, and made the
  topology tables dynamic. `UPDATING` (2023-08-03) says every out-of-tree module needed a rebuild: the
  bound is part of the kernel's binary interface to modules.
- arm64 went from 2 to 96 (2015), to 256 (2018) and to 1024 (2023).

### Dense ids, and memory only for present processors

- `sys/x86/x86/mp_x86.c`: "Assign CPU IDs to local APIC IDs and disable any CPUs beyond
  MAXCPU. CPU 0 is always assigned to the BSP." The processor id is dense, and `apic_cpuids[]`,
  sized `max_apic_id + 1` at boot, maps a hardware id to it.
- `sys/amd64/amd64/mp_machdep.c`, `start_all_aps`: the boot stack, the double-fault, machine-check,
  NMI and debug stacks and the per-processor data area come from an allocation for each present
  processor, in its own memory domain (`kmem_malloc_domainset(DOMAINSET_PREF(domain), ...)`).
- What `MAXCPU` sizes statically is small: `cpu_apic_ids[]`, `dpcpu_off[]`, `cpuid_to_pcpu[]`
  (`sys/kern/subr_pcpu.c`) and a reserved range of kernel virtual addresses for the
  per-processor pages (`sys/amd64/amd64/pmap.c`).
- UMA sizes its per-processor caches by `mp_maxid`, measured at boot, not by `MAXCPU`
  (`sys/vm/uma_int.h`).
- `CPU_FOREACH` walks `0..mp_maxid` and skips absent processors (`sys/sys/smp.h`).

### Memory domains

- `MAXMEMDOM` is 8 on amd64 and arm64 (`param.h`), an option like `MAXCPU`. The
  2016 commit that raised it reasons that "8 memory domains should handle a quad-socket board with
  dual-domain processors" (7ecf8cab6f4b).
- The boot sets `vm_ndomains` (`sys/vm/vm_phys.c`). The SRAT reader stops with "SRAT: Too many
  memory domains" when the machine has more than the bound, and the kernel boots as one domain
  (`sys/dev/acpica/acpi_pxm.c`).
- Allocation policies are round robin, first touch, prefer and interleave
  (`sys/sys/domainset.h`), since FreeBSD 12.

### Locks

- The adaptive mutex spins only while the owner is running on another processor, then blocks on a
  turnstile (`sys/kern/kern_mutex.c`). A turnstile lends the waiter's priority to
  the owner (`sys/kern/subr_turnstile.c`), after Solaris 7.
- SMPng removed Giant one subsystem at a time. *Recalled*: the work ran from FreeBSD 5 through 7.

### Bounds sized from the machine

- The boot derives `maxusers` from RAM, and `maxproc` from it (`sys/kern/subr_param.c`,
  `init_param2`); both are tunables.

## NetBSD

- `MAXCPUS` is 256 on amd64 (`sys/arch/amd64/include/param.h`).
- Adaptive mutexes and turnstiles as in FreeBSD, both after Solaris (`sys/kern/kern_mutex.c`,
  `sys/kern/kern_turnstile.c`).
- Per-processor storage can grow after boot: `percpu_cpu_enlarge` grows every processor's area
  with a cross-call (`sys/kern/subr_percpu.c`). Stronger than FreeBSD here, since a module can
  add per-processor data at run time.
- The SRAT reader allocates its node array by the node count found (`sys/dev/acpi/acpi_srat.c`). Free page
  buckets cap at 8 nodes, and past that the kernel buckets by package (`sys/uvm/uvm_page.c`,
  `uvm_page_rebucket`).

## DragonFly

- `MAXCPU` is 256 (`sys/cpu/x86_64/include/param.h`).
- Each processor runs its own scheduler, and scheduling a thread on another processor is a message
  sent by interprocessor interrupt (`sys/kern/lwkt_thread.c`). There is one queue for each pair of
  processors, with an index only the sender writes and one only the receiver writes
  (`sys/kern/lwkt_ipiq.c`, `sys/sys/thread.h`). This is nearest to §11 (SMP: per-CPU run queues,
  message-based migration), and stronger than FreeBSD for a microkernel's scheduler.
- Tokens serialize a thread only while it runs; blocking releases them and the thread takes them again
  when it resumes (`sys/kern/lwkt_token.c`).

## OpenBSD, the counterexample

- `MAXCPUS` is 255 (`sys/arch/amd64/include/cpu.h`).
- The kernel lock is one ticket lock with per-processor nesting (`sys/sys/mplock.h`,
  `sys/kern/kern_lock.c`). A system call marked `NOLOCK` in `syscalls.master` skips it
  (`sys/sys/syscall_mi.h`). Of 220 standard entries, 99 are `NOLOCK` and 121 are not. `read`,
  `write`, `open` and `close` are `NOLOCK`; `link` and `unlink` are not. *Recalled*: many `NOLOCK`
  calls still take the kernel lock deeper in, for example in the file system.
- The lesson for nife: a global lock taken off one entry at a time leaves the slow paths behind it,
  and the slowest common one sets the scaling.

## Linux, the cross-check

- `NR_CPUS` goes to 8,192 on x86_64 when masks live off the stack, and 512 without
  (`arch/x86/Kconfig`).
- The boot sets `nr_cpu_ids` from the possible mask (`kernel/smp.c`), and every walk uses it.
- Linux maps per-processor areas for possible processors, grouped by node and backed lazily
  (`mm/percpu.c`).
- `MAX_NUMNODES` is `1 << NODES_SHIFT`, 64 by default on x86_64 (`arch/x86/Kconfig`).
- The queued spin lock packs an MCS queue into 4 bytes (`kernel/locking/qspinlock.c`).
- `pid_max` scales with the processor count (`kernel/pid.c`).

## seL4

- `KernelMaxNumNodes` defaults to 1 (`config.cmake`) and cannot exceed the bits in a word on
  x86 (`src/arch/x86/smp/ipi.c`). Kernel stacks and idle threads are static arrays sized by it
  (`src/kernel/stack.c`).
- The kernel runs under one CLH queue lock (`include/smp/lock.h`, `src/smp/lock.c`).
- Peters, Danis, Elphinstone and Heiser, "For a Microkernel, a Big Lock Is Fine", APSys 2015: on
  4-core x86 and Arm machines the big lock cost 10% and 20% of a system call, against about 30%
  and 60% for fine-grained locking. The worst case plateaued after 3 cores. For 8 cores and likely
  beyond, the choice of lock did not matter for Redis. The paper proposes a clustered multikernel
  past about 8 cores, and chose CLH because ticket locks do not scale. Its premise is short hold
  times and long gaps between acquisitions.

## Barrelfish

- Baumann et al., "The Multikernel", SOSP 2009. Three principles: communication between cores is
  explicit, the structure is hardware-neutral, and the system replicates state rather than sharing it (p. 2).
- On a 4-socket, 16-core machine an update to shared data cost under 30 cycles on one core and
  about 12,000 more when 16 cores wrote it; past four cache lines, a call to a server core was
  cheaper (pp. 3-4).
- A one-line message cost 180 cycles within a shared cache and 450 to 618 across sockets (p. 10,
  Table 2).
- A TLB shootdown by NUMA-aware multicast scaled across 32 cores where Linux's and Windows's
  interrupt-based ones grew linearly; Barrelfish was slower below about 10 cores (pp. 12-13).
- Barrelfish's capability system, modeled on seL4's, was in hindsight "unnecessarily complex, and
  no more efficient than scalable per-processor memory managers" (p. 10).
- The authors warn against quantitative conclusions from their largest benchmarks (p. 16).

## Lock scaling

- Boyd-Wickizer, Kaashoek, Morris and Zeldovich, "Non-scalable locks are dangerous", 2012: on 48
  cores, ticket locks made workloads collapse suddenly ("good performance with 25 cores completely
  collapses with 30"). MCS locks gave at least 3.5 times the throughput from about 1,000 changed
  lines.
- Mellor-Crummey and Scott, ACM TOCS 9(1), 1991. *Cited, not read*: the citation comes from
  Boyd-Wickizer's reference list.

## The bound rulings

- Threads in one process. FreeBSD bounds them by `max_threads_per_proc` (1,500, in
  `sys/kern/kern_thr.c`) and refuses with `EPROCLIM`. OpenBSD has only a system-wide `maxthread`,
  with 5 held back for root. NetBSD has `maxlwp` and `RLIMIT_NTHR` (`sys/kern/kern_proc.c`). Linux
  has `max_threads` and `RLIMIT_NPROC`.
- The user address space. FreeBSD on amd64 sets 32 GiB of data and 512 MiB of stack in `vmparam.h`,
  and its mmap is not bounded by the data limit (`vm_mmap.c`). OpenBSD allows 128 GiB of data, 128
  MiB by default, and 32 MiB of stack. NetBSD allows 8 GiB of data and 128 MiB of stack. On all
  three BSDs these limit the data segment and the stack, not the size of the address space. Linux
  keeps addresses below 2^47 unless a program asks for more (`DEFAULT_MAP_WINDOW` in
  `page_64_types.h`).
- Capability slots. The BSD descriptor tables start at 20 slots and grow, and FreeBSD keeps old
  tables on a list until exit. seL4 sizes a CNode at creation. Linux defaults to 1,024 descriptors.
- Clients of one server. No system publishes a count of clients per server. FUSE, on FreeBSD and
  Linux, bounds requests in flight. seL4 has per-thread IPC buffers, and sDDF fixes its regions at
  build time. Fuchsia's `fuchsia.io` copies through the channel, and only the block protocol's
  `AttachVmo` registers a client buffer. Against a capability on every call: it needs two reply
  slots and a map, an unmap and a shootdown per call. Against a registered buffer: a revoked frame
  faults the server in the middle of a request.
- One-page lists. *Recalled*, not read for this ruling. Multiboot2's boot information opens with
  `total_size`, and any number of tags follow up to it. UEFI's `GetMemoryMap` returns the map's
  size and asks the caller for a larger buffer when the map does not fit. seL4's extra boot
  information region, whose length `seL4_BootInfo` carries, is the model. seL4's untyped list is
  the warning: `CONFIG_MAX_NUM_BOOTINFO_UNTYPED_CAPS` fixes its length, and the kernel drops memory
  past it.
- Program arguments. *Recalled*: `ARG_MAX` is 512 KiB on 64-bit FreeBSD, 512 KiB on OpenBSD and
  256 KiB on NetBSD (`sys/sys/syslimits.h` in each), and Linux allows a quarter of the stack limit
  (`fs/exec.c`). In each it is a kernel setting, and no exec layout carries it.
- File handles. *Recalled*, not read for this ruling. A FreeBSD file descriptor is an `int`, and
  `fdgrowtable` grows the table as a process opens more. OpenBSD's is an `int` too, with 512 open
  files by default. A Linux descriptor is an `int`, and an seL4 capability pointer is a machine
  word. Each publishes 32 bits or more and keeps the count of open handles out of the interface.
- The spawnable image. FreeBSD's ELF activator checks the data size against `RLIMIT_DATA`, the text
  size against `maxtsiz` and the total against `RLIMIT_VMEM`, and refuses with `ENOMEM`
  (`sys/kern/imgact_elf.c`); `MAXTSIZ` is 32 GiB on amd64 (`sys/amd64/include/vmparam.h`) and a
  tunable. OpenBSD refuses text past `MAXTSIZ`, 512 MiB on amd64, and data past `RLIMIT_DATA`
  (`sys/kern/kern_exec.c`, `sys/arch/amd64/include/vmparam.h`). NetBSD does the same with `MAXTSIZ`
  at 8 GiB on amd64 (`sys/kern/kern_exec.c`, `sys/arch/amd64/include/vmparam.h`). Linux checks a
  segment only against `TASK_SIZE` (`fs/binfmt_elf.c`), and `RLIMIT_AS` and `RLIMIT_DATA` apply as
  it maps them (`may_expand_vm` in `mm/mmap.c`). None publishes a small fixed ceiling on an
  executable.
- The initial ramdisk. OpenBSD sizes its memory root by `MINIROOTSIZE` in the kernel
  (`sys/dev/rd.c`), and `rdsetroot` refuses a file system larger than that space ("ramdisk too
  small", `usr.sbin/rdsetroot/rdsetroot.c`). NetBSD sizes it by `MEMORY_DISK_ROOT_SIZE`
  (`sys/dev/md_root.c`), and `mdsetimage` refuses an image too big for the buffer
  (`usr.sbin/mdsetimage/mdsetimage.c`). With `MEMORY_DISK_DYNAMIC`, NetBSD takes the size the loader
  passes (`md_root_setconf`). FreeBSD sizes an embedded root by the `MD_ROOT_SIZE` option, in
  kilobytes, and takes a preloaded one at the length the loader gives (`md_preloaded`, both in
  `sys/dev/md/md.c`). Linux reserves whatever initramfs the loader reports, refusing only a range
  that is not memory or is already reserved (`init/initramfs.c`).

*Name: provisional. calef names files.*
