# Local resource budget

Budget memory per host across the whole swarm. The coordinator owns the
concurrency budget for active chats, their helpers, CLI workers and browsers.
Give each worker its share before it starts. Reuse idle chats for queued work
and share one read-only copy of large inputs. An independent review can run
after its author finishes.

Measure the app footprint and system headroom before the first wave, before
adding capacity and during long or memory-heavy operations. On macOS, Activity
Monitor's Memory tab shows app usage and memory pressure. Shell equivalents
include `top -l 1 -o mem -stats pid,command,mem`, `memory_pressure -Q`,
`sysctl vm.swapusage` and `df -h` on the swap volume. Record a baseline and a
sample under load. Allow room for other applications and for peak work such
as opening a browser or unpacking a corpus. When the cost per worker is
unknown, start a small wave and measure it before adding another.

If the app footprint climbs rapidly, pressure rises, swap keeps growing or
disk headroom erodes, stop admitting work and checkpoint the active assignments.
Reduce or drain the swarm's own memory-heavy workers while the queued IDs stay
on the board. Verify that pressure and swap have stabilized before resuming
with fewer concurrent workers. After a restart, reconcile saved outputs and
live worker IDs before dispatching replacements.
