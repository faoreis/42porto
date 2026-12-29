*This project has been created as part of the 42 curriculum by faribeir.*

# Codexion

## Description

Codexion is a concurrency simulation written in C with POSIX threads. It is a
variation of the Dining Philosophers problem.

A group of coders sits around a circular table, with one USB dongle between
each pair of neighbours. A coder needs both adjacent dongles to compile, then
debugs and refactors, and starts again. A coder who does not start compiling
within `time_to_burnout` milliseconds burns out, and the simulation stops.

The goal is to share the dongles fairly, without deadlocks, data races or
memory leaks.

## Instructions

### Compilation

```bash
make
```

Other rules: `make clean`, `make fclean`, `make re`.

### Usage

```bash
./codexion number_of_coders time_to_burnout time_to_compile time_to_debug \
	time_to_refactor number_of_compiles_required dongle_cooldown scheduler
```

All arguments are mandatory. Times are in milliseconds.

| Argument | Meaning | Minimum |
|---|---|---|
| `number_of_coders` | coders, and also dongles | 1 |
| `time_to_burnout` | maximum time between two compile starts | 1 |
| `time_to_compile` | time spent compiling | 1 |
| `time_to_debug` | time spent debugging | 1 |
| `time_to_refactor` | time spent refactoring | 1 |
| `number_of_compiles_required` | compiles each coder must complete | 1 |
| `dongle_cooldown` | time a released dongle stays unavailable | 0 |
| `scheduler` | `fifo` or `edf` | - |

### Examples

```bash
./codexion 5 800 200 200 200 5 0 fifo    # ends without burnout
./codexion 4 600 200 100 100 5 50 edf    # uses a cooldown
./codexion 4 310 200 100 100 5 0 fifo    # a coder burns out
./codexion 1 800 200 200 200 5 0 fifo    # a single coder always burns out
```

### Schedulers

- **fifo**: each request takes a ticket, and the lowest ticket is served first.
- **edf** (Earliest Deadline First): the request with the closest deadline is
  served first, where `deadline = last_compile_start + time_to_burnout`.

If two keys are equal, the lowest coder id goes first, so the order is
deterministic.

## Blocking cases handled

- **Deadlock**: a coder takes both dongles in one step or takes none, so nobody
  holds one dongle while waiting for another (no hold and wait). Dongle mutexes
  are always locked in index order, which prevents circular wait.
- **Starvation**: every dongle has a priority queue. A waiting request keeps
  its key while newer requests get higher ones, so it eventually reaches the
  top of both queues.
- **Waiting chains**: if all coders asked at the same time, each could wait for
  the previous one. Even coders therefore start half a compile time later.
- **Cooldown**: a released dongle stores the time when it becomes available
  again, and cannot be taken before that.
- **Single coder**: there is only one dongle, so the coder takes it, cannot
  compile, and burns out.
- **Burnout detection**: a separate monitor thread checks all coders about
  every 0.5 ms, so a sleeping or waiting coder is still detected in time.
- **Log order**: once a burnout is printed, no other message can follow it.
- **Clean stop**: waits are split into short sleeps that check the stop flag,
  so all threads finish quickly and can be joined before memory is freed.
- **Initialization failure**: only the resources that were created are
  destroyed.

## Thread synchronization mechanisms

The program uses one thread per coder and one monitor thread.

| Mechanism | Protects |
|---|---|
| `mutex` (one per dongle) | dongle state, availability time and queue |
| `cond` (one per dongle) | wakes up coders waiting for that dongle |
| `state_mutex` (one per coder) | last compile start and compile count |
| `stop_mutex` | the stop flag |
| `log_mutex` | the output |
| `ticket_mutex` | the FIFO ticket counter |

- **Taking dongles**: the coder locks both dongle mutexes and checks that its
  request is at the top of both queues, that both dongles are free and that
  the cooldown is over. Otherwise it waits with `pthread_cond_timedwait` for
  about 1 ms and checks again.
- **Releasing dongles**: the coder updates each dongle and calls
  `pthread_cond_broadcast` to wake up the waiting neighbours.
- **Preventing a race with the monitor**: the monitor keeps `state_mutex`
  locked while it checks and announces a burnout, so the coder cannot start
  compiling in between.
- **Consistent logs**: messages are printed with `log_mutex` locked, after
  checking the stop flag. The monitor sets this flag and prints the burnout
  under the same mutex.

Mutexes are never held while a coder compiles, debugs or refactors.

## Resources

- `man pthread_create`, `man pthread_mutex_lock`, `man pthread_cond_timedwait`
- [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/),
  concurrency chapters
- [Dining philosophers problem](https://en.wikipedia.org/wiki/Dining_philosophers_problem)

### Use of AI

An AI assistant (Claude) was used to plan the project, explain threads,
mutexes and condition variables, write a large part of the code, review it,
write tests, and draft this README. I integrated the code and studied it in
order to explain and modify it.