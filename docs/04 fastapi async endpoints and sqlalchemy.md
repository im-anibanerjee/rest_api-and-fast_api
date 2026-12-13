# 04 — Async Endpoints & SQLAlchemy (FastAPI)

This is doc 4 of the FastAPI series, picking up right after doc 03's routers-and-dependency-injection rebuild. Every route so far — across docs 01, 02, and 03 — stored its data in a plain Python `dict` sitting in memory. That was deliberate: it kept the lesson focused on HTTP, validation, and structure without a database in the way. This doc removes that training wheel. The same four-file app from doc 03 gets a real database behind it, wired in through SQLAlchemy, and every route becomes an `async def` route for real — which means this is also the doc where `async def` actually has to earn its keep, instead of just being syntax you copy because FastAPI examples use it.

Two things get covered together on purpose: **what `async def` is actually for** (and the real, provable way it can go wrong), and **SQLAlchemy** (the library that lets Python code talk to a real database without hand-writing every `insert`/`select` as a raw string). They're taught together because in this app, almost every `async def` route exists specifically to `await` a database call — the two ideas meet at exactly that point.

Everything below was run for real — the demo app was actually started, its routes actually called, and the database file it writes to was actually inspected afterward to confirm the data is genuinely there, not just echoed back in a response. See the last section of this doc for the exact method.

---

## 1. What `async def` is actually for — and the one way it goes badly wrong

### Simple version
A normal Python function runs start to finish, blocking everything else, before control returns to whoever called it. `async def` creates a different kind of function — a *coroutine* — that can pause itself at an `await` point, let something else run while it's waiting, and resume later. FastAPI uses this to handle many requests on a single thread: while one request is *waiting* for something slow (a database reply, a call to another service), FastAPI can work on a different request in that same gap, instead of just sitting idle.

### Real-life example
Think of a single waiter at a restaurant, instead of a separate waiter per table. A bad waiter walks to table 3, places the order, then just *stands there* staring at the kitchen until that exact order is ready, ignoring every other table the whole time. A good waiter places the order at table 3, and immediately goes to take table 5's order while the kitchen works — then comes back to table 3 the moment their food is up. Nothing about the kitchen got faster; the waiter just stopped wasting their own time standing around waiting. `async def` is the good waiter. `def` making a blocking call is the bad one — except FastAPI gives every bad waiter their own separate kitchen entrance (a thread), so blocking waiters don't block each other, they just each walk at their own pace.

### Real-world use case
A route that queries a database spends almost all of its time *waiting* — waiting for the network round-trip to the database server, waiting for the database to actually run the query, waiting for the result to come back. The route's own Python code (build the query, format the response) takes microseconds; the waiting takes milliseconds. `async def` lets FastAPI use that waiting gap to go handle a different request entirely, so one slow database call doesn't stall every other user hitting the API at the same moment.

### Technical deep dive — and the gotcha, proven for real
FastAPI handles the two kinds of route functions completely differently, and this difference is the whole reason the gotcha below is real and not theoretical:

- A **`def` route** (no `async`) is automatically run in a separate worker thread, out of FastAPI's own thread pool. Several `def` requests arriving at once genuinely run in parallel, each in its own thread — a blocking call inside one doesn't block any other.
- An **`async def` route** runs directly on FastAPI's single event loop — the same one thread that's also juggling every other `async def` request currently in flight. There's no thread pool underneath it. If an `async def` route calls something that *blocks* (a plain `time.sleep(...)`, a synchronous/blocking database driver, anything that doesn't `await`), it freezes that one event loop completely — and since every `async def` request shares that same event loop, **every other `async def` request happening right now freezes too**, not just this one.

**Those two bullets, explained from scratch: threads, thread pools, and the event loop.**

### Simple version

A **thread** is just one single "worker" inside your running program that does things one step at a time, in order. A **worker thread** is a thread whose whole job is "go do this one task, and let me know when it's done" — separate from whichever thread is directing the overall show. A **thread pool** is a small standing team of these worker threads that FastAPI keeps ready and waiting, so it doesn't have to hire (create) a brand new one from scratch every single time a request comes in — it just hands the work to whichever worker thread is currently free.

For `def` routes, FastAPI hands each request to one of these ready-and-waiting worker threads. Since each request gets its *own* worker, several requests really can be worked on at the same time, side by side — one worker being slow doesn't stop the others from getting their own work done.

For `async def` routes, there is no team at all — there's exactly **one** single worker (the "event loop") handling *every single* `async def` request in the whole app. That one worker is specifically trained to never just stand around doing nothing: the instant it has to wait for something (a database reply, a timer), it puts that request on hold and goes to work on a different request in the meantime, then comes back. But if you ever make that one single worker personally stop and do something slow *themselves*, with no way to put it on hold — every other request freezes too, because there's only one worker, and they're now stuck.

### Real-life example

Picture a call center.

For the `def` side: the call center keeps several agents sitting at their desks already, ready to go (the thread pool). A call comes in, it's routed to whichever agent is free right now (a worker thread "out of the pool"). If agent A gets a slow caller who takes forever, that has zero effect on agent B — B is a completely different person, already handling a different call at the same time. That's genuine, physical parallelism: multiple people, multiple phones, happening together.

For the `async def` side: there is no team. There's exactly **one** agent, period, handling every call that comes in through this line. This one agent is really good at their job in one specific way — the moment a caller says "let me check on that, hold on" (an `await`), the agent says "sure, I'll put you on hold" and *immediately* picks up a different ringing line while the first caller's thing is being sorted out. They keep bouncing between every call that's currently "on hold," picking each one back up the instant it's ready. That's how one single agent can seem to handle many calls "at once" — they're never idle, just constantly hopping between calls that are waiting.

But now imagine that same one agent, mid-call, personally walks away from the desk to go physically dig through a filing cabinet for ten minutes, instead of putting the caller on hold and letting someone check it electronically. While that agent is off doing that, **every single other caller on every other line just sits in dead silence** — not because their own request is slow, but because the *only* agent who could possibly help them is busy, off doing something that doesn't know how to say "hold on, I'll be right back." That's exactly what `time.sleep(...)` inside an `async def` route does: it's a blocking action that doesn't know how to "put the call on hold," so it freezes the one and only available worker — and since that worker is shared by every `async def` request happening right now, they all freeze with it.

### Real-world use case

This is precisely what this doc's three test routes (shown right below) proved with a real server and a stopwatch:

`/slow-sync` is the call-center-with-a-team case. Two requests come in, each gets its own thread/agent, both finish in parallel — total time for both: ~1 second, same as if there'd only been one request at all.

`/slow-async-blocking` is the one-agent-who-walks-away case. The first request's plain `time.sleep(1)` is the agent abandoning the desk — it doesn't tell the event loop "I'm waiting, go help someone else," it just makes the *entire* single worker unavailable for a full second. The second request can't even start until the first one finishes and the one worker becomes free again. Two requests, run one after another instead of together: ~2 seconds total.

`/slow-async-correct` is the "please hold" case. `await asyncio.sleep(1)` *does* know how to tell the event loop "go ahead and help someone else, I'll let you know when I'm ready" — so the one worker bounces between both requests' waiting periods, and both finish together: ~1 second total, same as the team-of-agents version.

### Technical deep dive — connected back to those exact numbers

This is why `def` routes and `async def` routes are handled so differently under the hood: a `def` route is dispatched to FastAPI's thread pool (several real OS-level threads, so blocking calls in different threads genuinely don't interfere with each other — this is also why `time.sleep()` specifically releases Python's GIL while it's sleeping, which `12 python gil.md` covers in full). An `async def` route instead runs directly on the single event loop thread, with zero threads backing it up — so `await`ing something that's built to cooperate (like `asyncio.sleep`, or an async database driver) lets the loop serve other requests during the wait, while calling something blocking (`time.sleep`, a synchronous driver call, anything without `await`) stalls that one shared thread completely, and every other `async def` request currently in flight stalls with it. The 1.03s / 2.00s / 1.00s numbers below are that exact mechanism, measured rather than asserted.

This was actually tested, not just asserted. Three near-identical routes were built:

```python
@app.get("/slow-sync")
def slow_sync():
    time.sleep(1)          # def route: FastAPI runs this in its own thread
    return {"route": "slow-sync"}

@app.get("/slow-async-blocking")
async def slow_async_blocking():
    time.sleep(1)          # async def route calling a BLOCKING function - the bug
    return {"route": "slow-async-blocking"}

@app.get("/slow-async-correct")
async def slow_async_correct():
    await asyncio.sleep(1) # async def route doing it correctly
    return {"route": "slow-async-correct"}
```

Then, against a real running `uvicorn` server, two requests were fired at each route *at the same time* and the total wall-clock time was measured:

```
/slow-sync:             two concurrent requests, total wall time = 1.03s
/slow-async-blocking:   two concurrent requests, total wall time = 2.00s
/slow-async-correct:    two concurrent requests, total wall time = 1.00s
```

Read those three numbers carefully, because they're the entire lesson:

- `/slow-sync` — two `def` routes, each sleeping 1 second, finished together in ~1 second total. FastAPI's thread pool genuinely ran them in parallel.
- `/slow-async-blocking` — two `async def` routes, each "sleeping" 1 second with a blocking `time.sleep`, took ~2 seconds total, not 1. The second request couldn't even *start* its own sleep until the first one's blocking call finally let go of the one shared event loop. They serialized, back to back, exactly as if nothing about this was async at all.
- `/slow-async-correct` — the same two routes, but using `await asyncio.sleep(...)` instead, finished together in ~1 second, same as the thread-pooled version. `asyncio.sleep` actually yields control back to the event loop instead of freezing it, so the second request's sleep could start while the first was still waiting.

![Timeline diagram of the three routes' two concurrent requests plotted against real measured wall-clock time: /slow-sync finishes both requests together at 1.03s (thread pool genuinely parallel), /slow-async-blocking serializes them back to back for 2.00s (the second request can't start until the first's blocking sleep lets go), and /slow-async-correct finishes both together at 1.00s (asyncio.sleep yields control back so the second request starts immediately)](../diagrams/doc04_async_vs_blocking_timeline.png)

This connects directly back to `12 python gil.md`'s own `time.sleep()` vs `asyncio.sleep()` demo (three tasks under `gather`: 3.00s staircased vs 1.00s concurrent) — it's the exact same underlying rule, just now proven against a real HTTP server instead of a plain Python script.

### Connecting back
`async def` isn't free concurrency, and it isn't automatically "faster." It's a specific tool for the specific situation where a route spends most of its time *waiting* on something external — and it only delivers that benefit if literally everything it awaits is genuinely non-blocking all the way down. The instant one blocking call sneaks into an `async def` route, it stops behaving like `async def` entirely and starts behaving like the single worst-case scenario: one slow request freezing every other request in the whole app. This is exactly why this doc pairs `async def` with SQLAlchemy's *async* engine specifically, instead of SQLAlchemy's older synchronous one — a synchronous database driver called from inside `async def` is precisely this bug, just wearing a library's name instead of a bare `time.sleep()`.

**"Make that one single worker personally stop and do something slow, with no way to put it on hold" — what that actually looks like in real code.**

### Simple version

"Putting it on hold" has one exact meaning in Python code: the word `await`, written in front of something that was *built* to pause politely — `asyncio.sleep(...)`, an async database driver, the async version of an HTTP client. When the event loop reaches one of those, it parks that request and goes to help someone else until the answer comes back.

"Doing something slow *themselves*, with no way to put it on hold" means calling an ordinary function that takes a long time and has no `await` in front of it — `time.sleep(...)`, the very popular `requests.get(...)` library for calling other websites, a normal (non-async) database driver, reading a huge file, a heavy calculation. Python simply runs that function from start to finish. While it runs, the one event-loop worker is stuck *inside* it and cannot look at anything else. Nothing crashes. No error appears. Every other request just quietly waits.

And you can't fix it by simply writing `await` in front of the slow call. `await` only works on things that were built to be awaited — `requests.get` isn't one of them, so `await requests.get(...)` still blocks for the full time *and then* crashes (proven below).

### Real-life example

Back to the call-center agent who is the only person answering every line. A caller asks "what's the status of my order?" There are two ways the agent can find out:

- **The order system on the computer.** The agent types the order number, the screen says "loading…", and the agent says "please hold one moment" and picks up the next ringing line. When the screen finishes loading, the agent comes back to the first caller. That's `await` — the waiting happens *without* the agent.
- **A paper file in the basement.** The agent has to personally walk down the stairs, search the cabinet, and walk back up. While the agent is on the stairs, no phone gets answered — not because those callers are refused, but because the only person who can answer is physically somewhere else. The phones just keep ringing until the agent returns, and then all those waiting calls get picked up in a rush. That's a blocking call like `time.sleep` or `requests.get` inside an `async def` route.

There are two honest ways out of the basement problem, and both are shown working below: give the agent a computer system instead of paper (use a library that supports `await`), or have the agent hand the basement trip to an intern while staying at the desk (run the blocking work in a separate worker thread — a plain `def` route does this automatically, and `asyncio.to_thread(...)` does it by hand).

### Real-world use case

A very common real mistake: an `async def` route that calls an outside company's API (weather, payments, maps) using the `requests` library — because `requests` is the library almost every Python tutorial teaches first. The app also has a `/health` route, the tiny "are you alive?" endpoint that load balancers and monitoring tools call every few seconds. `/health` does almost nothing and should answer instantly.

The damage: while *anyone* is waiting on that weather call, `/health` stops answering too. In production, if a health check takes long enough to time out, a load balancer can decide the whole server is dead and stop sending it traffic — for a server that was never actually broken, only frozen by one slow outside call. And every other user's request feels slow at the same time, with nothing in the error logs to explain why.

### Technical deep dive — the freeze, made visible and measured for real

**Step 1: watching the event loop freeze.** The smallest possible proof: plain Python, no FastAPI. A `ticker` task prints a line every half second, 8 times. As long as those lines keep coming on time, the event loop is free. A second task, `job`, waits 0.6 seconds and then does a 2-second piece of slow work, done three different ways.

**The complete file, exactly as it was run** (saved as `ticker_demo.py`):

```python
import asyncio
import sys
import time

START = time.perf_counter()

def now():
    '''
    returns seconds passed since the program started
    used only to stamp each printed line with a time
    '''
    return f"{time.perf_counter() - START:4.1f}s"

async def ticker():
    '''
    a tiny "still alive" task
    prints every 0.5 seconds, 8 times in total
    if these prints stop, the event loop is frozen
    '''
    for _ in range(8):
        print(f"[{now()}] tick - event loop is free")
        await asyncio.sleep(0.5)

def slow_report_blocking():
    '''
    a normal function that takes 2 seconds
    time.sleep cannot be paused or put on hold
    '''
    time.sleep(2)

async def job_blocking():
    '''
    the bug
    calls the slow function directly inside async code
    '''
    print(f"[{now()}] job: started, first waiting 0.6s (await asyncio.sleep)")
    await asyncio.sleep(0.6)
    print(f"[{now()}] job: starting slow work WITH time.sleep (blocking)")
    slow_report_blocking()
    print(f"[{now()}] job: done")

async def job_await():
    '''
    fix one
    use something built to be awaited
    '''
    print(f"[{now()}] job: started, first waiting 0.6s (await asyncio.sleep)")
    await asyncio.sleep(0.6)
    print(f"[{now()}] job: starting slow work WITH await asyncio.sleep")
    await asyncio.sleep(2)
    print(f"[{now()}] job: done")

async def job_to_thread():
    '''
    fix two
    the slow function stays exactly the same
    asyncio.to_thread runs it in a separate worker thread
    the event loop only awaits the result
    '''
    print(f"[{now()}] job: started, first waiting 0.6s (await asyncio.sleep)")
    await asyncio.sleep(0.6)
    print(f"[{now()}] job: handing slow blocking work to a worker thread (asyncio.to_thread)")
    await asyncio.to_thread(slow_report_blocking)
    print(f"[{now()}] job: done")

async def main(job):
    '''
    starts the clock
    runs ticker and the chosen job together with gather
    gather only returns when both of them have finished
    '''
    global START
    START = time.perf_counter()
    await asyncio.gather(ticker(), job())
    print(f"[{now()}] gather finished - both ticker and job are done")

if __name__ == "__main__":
    '''
    picks which job to run from the command line word
    asyncio.run starts the event loop, runs main, then shuts the loop down
    '''
    jobs = {"blocking": job_blocking, "await": job_await, "to_thread": job_to_thread}
    asyncio.run(main(jobs[sys.argv[1]]))
```

**How it was run.** The same file was run three times from a terminal, once per version. The word at the end picks which `job` function gets used:

```
python ticker_demo.py blocking
python ticker_demo.py await
python ticker_demo.py to_thread
```

**What `asyncio.run` and `asyncio.gather` actually do.** `asyncio.run(main(...))` is the on switch: it creates the event loop (the one worker), runs `main` on it, and turns the loop off when `main` is finished. Inside `main`, `asyncio.gather(ticker(), job())` takes the two async functions, turns each one into a **task** (a piece of work the event loop keeps track of and switches between), starts them in the order they're written (`ticker` first, then `job`), and then waits until **both** tasks have completely finished. Only then does the line after it, `gather finished`, run. `gather` doesn't create any new workers or threads. It just hands two tasks to the same one event loop.

**Two rules for reading every output below:**

1. The event loop runs **only one piece of code at a time**. `ticker` and `job` never truly run at the same instant. The loop switches between them.
2. A task gives control back to the loop **only** at an `await` (or when the function ends). Between two `await`s, a task keeps the loop all to itself, no matter how long that takes.

In call-center terms: the event loop is the one agent, `ticker` is a caller the agent has promised to say "still here" to every half second, and `job` is a second caller with a slow request.

**Version 1: `python ticker_demo.py blocking` (the bug). Entire real output:**

```
[ 0.0s] tick - event loop is free
[ 0.0s] job: started, first waiting 0.6s (await asyncio.sleep)
[ 0.5s] tick - event loop is free
[ 0.6s] job: starting slow work WITH time.sleep (blocking)
[ 2.6s] job: done
[ 2.6s] tick - event loop is free
[ 3.1s] tick - event loop is free
[ 3.6s] tick - event loop is free
[ 4.1s] tick - event loop is free
[ 4.6s] tick - event loop is free
[ 5.1s] tick - event loop is free
[ 5.6s] gather finished - both ticker and job are done
```

What happened, step by step:

| Time | Who is running | What happens | Printed |
|---|---|---|---|
| 0.0s | `ticker` | `gather` starts `ticker` first. It prints tick #1, then hits `await asyncio.sleep(0.5)`: "wake me at 0.5s". It hands control back to the loop. | `[ 0.0s] tick` |
| 0.0s | `job` | The loop starts `job` next. It prints "started", then hits `await asyncio.sleep(0.6)`: "wake me at 0.6s". It hands control back. | `[ 0.0s] job: started…` |
| 0.0s–0.5s | nobody | Both tasks are asleep. The loop just waits for the next alarm. | — |
| 0.5s | `ticker` | Its alarm goes off. It prints tick #2 and goes back to sleep: "wake me at 1.0s". | `[ 0.5s] tick` |
| 0.6s | `job` | Its alarm goes off. It prints "starting slow work", then calls `slow_report_blocking()`, which runs `time.sleep(2)`. There is **no `await`** here, so `job` never hands control back. The loop is now stuck inside this call. | `[ 0.6s] job: starting slow work…` |
| 1.0s, 1.5s, 2.0s | nobody can | `ticker`'s alarm went off at 1.0s, but the loop is still inside `time.sleep(2)` and cannot wake it. These ticks never happen. | *(nothing)* |
| 2.6s | `job` | `time.sleep(2)` finally returns. `job` carries straight on (there's no `await` in between), prints "done", and the function ends. Only now does control go back to the loop. | `[ 2.6s] job: done` |
| 2.6s | `ticker` | The loop sees `ticker`'s alarm is 1.6 seconds overdue and wakes it. It prints tick #3 and sleeps until 3.1s. | `[ 2.6s] tick` |
| 3.1s–5.1s | `ticker` | Nothing is in the way any more, so ticks #4 to #8 come every 0.5s. | `[ 3.1s]` … `[ 5.1s] tick` |
| 5.6s | `main` | `ticker`'s last sleep ends, its `for` loop is over, and it finishes. Both tasks are done, so `gather` returns and `main` prints. | `[ 5.6s] gather finished…` |

Look at the gap between `0.5s` and `2.6s`: **no ticks at all for two full seconds.** The ticker didn't do anything wrong. It was ready to tick at 1.0s, 1.5s and 2.0s, but the one event-loop worker was inside `time.sleep(2)` the entire time and never came back to it. That gap *is* "every other request freezes too", printed on screen.

Two more details in this output are worth noticing. First, `job: done` prints **before** the 2.6s tick. That's rule 2: after `time.sleep(2)` returns, `job` still has the loop to itself until it reaches an `await` or ends, so it finishes first. Second, the missed ticks are **not made up afterwards**: there's only one tick at 2.6s, not three in a row. `ticker` only ever has one alarm set at a time, so the ticks for 1.0s, 1.5s and 2.0s are simply lost, and every tick after that is pushed 1.6 seconds later. That's why this version ends at **5.6s** instead of 4.0s.

**Version 2: `python ticker_demo.py await` (fix one). Entire real output:**

```
[ 0.0s] tick - event loop is free
[ 0.0s] job: started, first waiting 0.6s (await asyncio.sleep)
[ 0.5s] tick - event loop is free
[ 0.6s] job: starting slow work WITH await asyncio.sleep
[ 1.0s] tick - event loop is free
[ 1.5s] tick - event loop is free
[ 2.0s] tick - event loop is free
[ 2.5s] tick - event loop is free
[ 2.6s] job: done
[ 3.0s] tick - event loop is free
[ 3.5s] tick - event loop is free
[ 4.0s] gather finished - both ticker and job are done
```

What happened, step by step:

| Time | Who is running | What happens | Printed |
|---|---|---|---|
| 0.0s | `ticker` | Prints tick #1, then `await asyncio.sleep(0.5)`: "wake me at 0.5s". It hands control back. | `[ 0.0s] tick` |
| 0.0s | `job` | Prints "started", then `await asyncio.sleep(0.6)`: "wake me at 0.6s". It hands control back. | `[ 0.0s] job: started…` |
| 0.5s | `ticker` | Prints tick #2 and sleeps until 1.0s. | `[ 0.5s] tick` |
| 0.6s | `job` | Prints "starting slow work", then `await asyncio.sleep(2)`: "wake me at 2.6s". Because this is an `await`, `job` hands control back **immediately**. The loop is free. | `[ 0.6s] job: starting slow work…` |
| 1.0s, 1.5s, 2.0s, 2.5s | `ticker` | The loop is free, so every alarm is answered on time. Ticks #3 to #6. | `[ 1.0s]` … `[ 2.5s] tick` |
| 2.6s | `job` | Its 2-second alarm goes off. It prints "done" and ends. | `[ 2.6s] job: done` |
| 3.0s, 3.5s | `ticker` | Ticks #7 and #8. | `[ 3.0s]`, `[ 3.5s] tick` |
| 4.0s | `main` | `ticker`'s last sleep ends and it finishes. Both are done, so `gather` returns. | `[ 4.0s] gather finished…` |

The job still takes its full 2 seconds (from 0.6s to 2.6s), exactly like the bug. The only difference is that during those 2 seconds the loop kept answering `ticker` on time.

**Version 3: `python ticker_demo.py to_thread` (fix two). Entire real output:**

```
[ 0.0s] tick - event loop is free
[ 0.0s] job: started, first waiting 0.6s (await asyncio.sleep)
[ 0.5s] tick - event loop is free
[ 0.6s] job: handing slow blocking work to a worker thread (asyncio.to_thread)
[ 1.0s] tick - event loop is free
[ 1.5s] tick - event loop is free
[ 2.0s] tick - event loop is free
[ 2.5s] tick - event loop is free
[ 2.6s] job: done
[ 3.0s] tick - event loop is free
[ 3.5s] tick - event loop is free
[ 4.0s] gather finished - both ticker and job are done
```

Step by step, this is identical to version 2 except for one moment:

| Time | Who is running | What happens | Printed |
|---|---|---|---|
| 0.6s | `job` | Prints "handing slow blocking work…", then `await asyncio.to_thread(slow_report_blocking)`. `to_thread` gives the exact same blocking function to a **separate worker thread** and `job` waits for it with `await`, so control goes straight back to the loop. | `[ 0.6s] job: handing…` |
| 0.6s–2.6s | worker thread | The worker thread sits inside `time.sleep(2)`. That thread is stuck, but it isn't the event loop, so the loop keeps answering `ticker` at 1.0s, 1.5s, 2.0s and 2.5s. | ticks as in version 2 |
| 2.6s | `job` | The worker thread finishes, the loop wakes `job`, and it prints "done". | `[ 2.6s] job: done` |

Here the slow function is the exact same blocking `time.sleep(2)` as the bug. The only difference is *which* worker it blocks: an extra worker thread (the intern doing the basement trip) instead of the one event loop everybody depends on.

**All three side by side:** the job always runs from 0.6s to 2.6s, because the slow work takes 2 seconds no matter what. What changes is whether `ticker` gets answered during those 2 seconds. With the bug it doesn't: three ticks are lost and the whole program ends at 5.6s. With either fix it does: all 8 ticks arrive on time and the program ends at 4.0s.

**Step 2: the same freeze inside a real FastAPI server.** A fake "outside weather company" was started on port 8101 that always takes 2 seconds to answer, and this app was started on port 8100:

```python
import httpx
import requests
from fastapi import FastAPI

app = FastAPI()
WEATHER_URL = "http://127.0.0.1:8101/forecast"

@app.get("/health")
async def health():
    '''
    should answer instantly
    used by load balancers to ask "are you alive?"
    '''
    return {"status": "ok"}

@app.get("/weather-blocking")
async def weather_blocking():
    '''
    the bug
    requests.get is a normal blocking library call
    it has no await, so it cannot put the request on hold
    the one event loop thread sits frozen for 2 seconds
    '''
    r = requests.get(WEATHER_URL)
    return r.json()

@app.get("/weather-correct")
async def weather_correct():
    '''
    fix one
    httpx.AsyncClient is built to cooperate with the event loop
    await hands control back while waiting for the reply
    '''
    async with httpx.AsyncClient() as client:
        r = await client.get(WEATHER_URL)
    return r.json()

@app.get("/weather-def")
def weather_def():
    '''
    fix two
    a plain def route runs in a worker thread from the thread pool
    the blocking requests.get only freezes that one worker thread
    the event loop stays free for everyone else
    '''
    r = requests.get(WEATHER_URL)
    return r.json()
```

On its own, `/health` answered in `0.020s`. Then a client called one of the weather routes, waited 0.2 seconds, and called `/health` while the weather call was still in progress. Real measured results (each run twice, same numbers both times):

```
/weather-blocking  took 2.02s -> {"city":"Kolkata","temp_c":31}
/health            took 1.82s -> {"status":"ok"}   (sent 0.2s after the weather call started)

/weather-correct   took 2.10s -> {"city":"Kolkata","temp_c":31}
/health            took 0.00s -> {"status":"ok"}   (sent 0.2s after the weather call started)

/weather-def       took 2.03s -> {"city":"Kolkata","temp_c":31}
/health            took 0.00s -> {"status":"ok"}   (sent 0.2s after the weather call started)
```

`1.82s` is not a random number: `/health` arrived 0.2 seconds into a 2-second blocking call, and had to sit and wait for the remaining 1.8 seconds until `requests.get` finished and the one event-loop worker came back. `/health` itself did no work at all — it was frozen purely by *someone else's* request. With either fix, the weather call still takes its full 2 seconds (the outside company is still slow — nothing can fix that), but `/health` answers instantly, because the event loop was never stuck.

**Step 3: proof that adding `await` to a blocking call doesn't fix it.**

```python
await requests.get("http://127.0.0.1:8101/forecast")
```

```
after 2.00s -> TypeError: object Response can't be used in 'await' expression
```

`requests.get(...)` runs first — fully blocking, the full 2 seconds — and only *after* it returns does Python try to `await` its result, which isn't an awaitable thing, so it crashes. The freeze already happened before the error even appeared. `await` doesn't change how a function runs; it only works with functions that were written to pause.

### Connecting back

The ticker's two-second silence is the call-center agent on the basement stairs: the phones (other requests) never stopped ringing, there was just nobody at the desk to answer them. `await` with a cooperating library is the computer system with a "loading…" screen — the agent says "please hold" and keeps answering other lines. `asyncio.to_thread` and a plain `def` route are the intern doing the basement trip — the slow, blocking work still happens exactly as before, just not on the one worker everybody else depends on. The `/health` numbers — `1.82s` frozen vs `0.00s` free — are the real-world cost of choosing the wrong one, measured rather than guessed.

---

## 2. The extended demo app

This builds directly on doc 03's app — same four files, same Accounts/Transfers domain — with one new file added and every route converted to talk to a real database instead of a Python `dict`.

### The folder layout now

```
fast_api/
    app/
        __init__.py
        main.py
        models.py          <- new: the SQLAlchemy ORM model(s)
        dependencies.py
        routers/
            __init__.py
            accounts.py
            transfers.py
```

Only one new file, `models.py`, sitting directly under `app/` alongside everything else. Nothing about the folder shape doc 03 already explained has changed.

```python
# app/models.py
from sqlalchemy import Float, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)
```

```python
# app/dependencies.py
from collections.abc import AsyncGenerator

from fastapi import Depends, Header, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo"

engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

VALID_API_KEY = "topsecret123"


class Pagination:
    def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
        self.skip = skip
        self.limit = limit


def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    if x_api_key != VALID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


async def get_account_or_404(account_id: int, db: AsyncSession = Depends(get_db)):
    from app.models import Account

    account = await db.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account
```

```python
# app/routers/accounts.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import Pagination, get_account_or_404, get_db
from app.models import Account

router = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


@router.get("", response_model=list[AccountOut])
async def list_accounts(pagination: Pagination = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account).offset(pagination.skip).limit(pagination.limit))
    return result.scalars().all()


@router.get("/{account_id}", response_model=AccountOut)
async def get_account(account: Account = Depends(get_account_or_404)):
    return account


@router.post("", status_code=201, response_model=AccountOut)
async def create_account(account_in: AccountIn, db: AsyncSession = Depends(get_db)):
    account = Account(holder=account_in.holder, balance=account_in.balance)
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


@router.patch("/{account_id}/balance", response_model=AccountOut)
async def update_balance(
    new_balance: float,
    account: Account = Depends(get_account_or_404),
    db: AsyncSession = Depends(get_db),
):
    account.balance = new_balance
    await db.commit()
    await db.refresh(account)
    return account
```

```python
# app/routers/transfers.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, verify_api_key
from app.models import Account

router = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])


class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: float = Field(gt=0)

    @model_validator(mode="after")
    def accounts_must_differ(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("from_account_id and to_account_id must be different")
        return self


@router.post("")
async def create_transfer(transfer: TransferRequest, db: AsyncSession = Depends(get_db)):
    from_acc = await db.get(Account, transfer.from_account_id)
    to_acc = await db.get(Account, transfer.to_account_id)
    if from_acc is None or to_acc is None:
        raise HTTPException(status_code=404, detail="One or both accounts not found")

    from_acc.balance -= transfer.amount
    to_acc.balance += transfer.amount
    await db.commit()
    return {"status": "ok", "transfer": transfer.model_dump()}
```

```python
# app/main.py
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.dependencies import engine
from app.models import Base
from app.routers import accounts, transfers


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Demo Accounts API v4 - async endpoints & SQLAlchemy", lifespan=lifespan)
app.include_router(accounts.router)
app.include_router(transfers.router)
```

### Which database engine — and a reference note on SQLite vs PostgreSQL vs MySQL vs SQL Server

This app runs against **PostgreSQL** — specifically because that's the real engine behind your actual job's stack (the NPR Intelligence Suite work in `work_notes` is FastAPI + PostgreSQL + SQLAlchemy + Alembic), so building this series against it means every pattern here transfers directly to code you'd actually write at work, not a stand-in.

Worth untangling explicitly, since three different engines have now come up across this whole interview-prep series and it's an easy set of names to blur together:

- **SQL Server, via SSMS** is what the entire SQL phase (`01 sql fundamentals.md` through `08 sql acid concurrency.md`) was built against — that's your real local setup (`LAPTOP-TT151GE1\SQLEXPRESS`). SSMS itself isn't a database — it's SQL Server's own administration tool, the way `psql` is PostgreSQL's. SSMS can't connect to anything except SQL Server.
- **PostgreSQL** is this doc's engine, and your actual job's engine. It has never appeared anywhere in the SQL phase docs — it's new as of this FastAPI doc.
- **MySQL** hasn't come up anywhere in this project at all, in any doc, so far — SQL Server and PostgreSQL are the only two real engines in play here.

And the direct answer to "is SQLite basically the same SQL lines as the rest": yes, in the sense that matters most day to day — every engine above speaks the same core language (`select`/`insert`/`update`/`delete`/`where`/`join` all look identical across all four), and the SQLAlchemy ORM code in this doc doesn't mention a specific engine anywhere at all. But they are **not** identical dialects — this is the same real difference the SQL phase's own setup note already flagged between SQL Server and Postgres: auto-increment columns are written as `IDENTITY` in SQL Server, `SERIAL`/`GENERATED ALWAYS AS IDENTITY` in Postgres, `AUTO_INCREMENT` in MySQL, and SQLite just does it automatically for an `INTEGER PRIMARY KEY`; "give me the top 10 rows" is `TOP 10` in SQL Server, `LIMIT 10` in Postgres/MySQL/SQLite. SQLAlchemy's whole value, proven below, is that it hides exactly these differences from your own code.

Here's the one line that actually changes per engine — everything else in `models.py`, `dependencies.py`, and both routers stays byte-for-byte identical regardless of which of these four you point it at:

| Engine | What you'd need installed | `DATABASE_URL` |
|---|---|---|
| SQLite | nothing — `pip install aiosqlite` | `sqlite+aiosqlite:///./accounts.db` |
| PostgreSQL *(this doc, and your job)* | a running Postgres server + `pip install asyncpg` | `postgresql+asyncpg://user:password@host/dbname` |
| MySQL | a running MySQL server + `pip install aiomysql` | `mysql+aiomysql://user:password@host/dbname` |
| SQL Server (your SSMS setup) | SQL Server already running + `pip install aioodbc` and an ODBC driver | `mssql+aioodbc://user:password@host/dbname?driver=ODBC+Driver+17+for+SQL+Server` |

This was tested for real, not just asserted — the exact same `models.py`, `dependencies.py`, `routers/accounts.py`, and `routers/transfers.py` from this section were run twice, once against a local **SQLite** file and once against a real, running **PostgreSQL 16** server, with nothing changed except that one `DATABASE_URL` line and swapping `aiosqlite` for `asyncpg`. Real output, same requests, both runs:

```
create: 201 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
get back: 200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
```

And querying the real Postgres database directly afterward (`psql`, not through the API at all) confirms the row is genuinely sitting there:

```
 id |   holder   | balance
----+------------+---------
  1 | Ravi Kumar |    5100
  2 | Priya Shah |    3100
```

This is the actual point of an ORM like SQLAlchemy: your route code, your models, your queries — none of it mentions SQLite or PostgreSQL or any other engine anywhere. The only place the specific database engine is named at all is that one connection string. That's a genuinely defensible interview answer, not a talking point: "the ORM code is engine-agnostic — I proved that by running the identical code against both SQLite and Postgres and diffing nothing but the connection string."

**One practical note for running this yourself:** unlike SQLite (which needs nothing) or SQL Server (which you already have via SSMS), PostgreSQL needs its own server actually installed and running on your machine before you can connect to it at all. The official installer at `postgresql.org/download/windows` includes both the server and `pgAdmin` (Postgres's own GUI, the rough equivalent of SSMS); after installing, `pip install asyncpg` is all this app needs on the Python side. If you'd rather not install a Postgres server to do these practice questions, the SQLite line from the table above works identically for every exercise below — just swap it back in and `pip install aiosqlite` instead.

### What every new piece is actually doing, and why you'd bother writing it

**What "ORM" even means, before the code.** Every piece below is part of an **ORM** — short for **O**bject-**R**elational **M**apper. Strip the jargon down to what it's actually doing: a database table is rows and columns; Python code works in classes and objects. An ORM is the translation layer that lets you write `Account(holder="Ravi", balance=5000)` — an ordinary Python object — and have it become a real row in a real `accounts` table, and lets you write `account.balance` and have it mean "the `balance` column of that row," instead of you hand-writing `INSERT INTO accounts (holder, balance) VALUES (...)` and `SELECT balance FROM accounts WHERE id = ...` as raw SQL strings every time. SQLAlchemy is the specific ORM library doing that translation here. Nothing below is new magic on top of that one idea — a `class` maps to a table, a class attribute maps to a column, and an instance of that class maps to one row.

Each piece below starts with the exact lines of code it's talking about (copied from the files above), followed by what each part of those lines does.

**1. `app/models.py` — the ORM model**

The code:

```python
class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)
```

What each part does:

- `class Base(DeclarativeBase): pass` — SQLAlchemy's required starting point. Every table you define has to inherit from some common `Base`, because that's how SQLAlchemy tracks "all the tables this app knows about" in one place. (This is what `Base.metadata.create_all` in `main.py` actually walks, later.)
- `class Account(Base)` — describes one table as a Python class.
- `__tablename__ = "accounts"` — the literal table name in the database.
- Each `Mapped[...]` line — one column. `id: Mapped[int] = mapped_column(primary_key=True)` means "this column is called `id`, holds an integer, and is this table's primary key."
- The `Mapped[int]` / `Mapped[str]` type hints — this is the modern (SQLAlchemy 2.0) typed style. The type hint is read by both SQLAlchemy (to know the column's Python type) and your editor/type checker (to know what `account.id` actually is), instead of the type living only inside `mapped_column(...)`'s arguments the way older SQLAlchemy code wrote it.

**2. `DATABASE_URL` and `create_async_engine`** (in `app/dependencies.py`)

The code:

```python
DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo"

engine = create_async_engine(DATABASE_URL)
```

What each part does:

- `engine` — SQLAlchemy's actual connection to the database. Everything else (sessions, queries) ultimately goes through it.
- `create_async_engine` (not the older `create_engine`) — specifically creates an *async-capable* engine.
- `+asyncpg` inside `DATABASE_URL` — names the async driver right inside the URL itself (`asyncpg` for Postgres, `aiosqlite` for SQLite). Paired with `create_async_engine`, this is what makes `await db.execute(...)` and `await db.get(...)` possible at all later.
- Why it matters — using the synchronous `create_engine` here, with a synchronous driver, inside `async def` routes would be exactly the `/slow-async-blocking` bug from [section 1](#1-what-async-def-is-actually-for--and-the-one-way-it-goes-badly-wrong): every database call would silently block the entire event loop.

**3. `async_sessionmaker(engine, ...)`** (in `app/dependencies.py`)

The code:

```python
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
```

What each part does:

- What a *session* is — a SQLAlchemy session is a single unit-of-work: a workspace for one request's worth of database operations (add this, query that, then commit or roll back all of it together).
- `async_sessionmaker(...)` — a factory that produces a fresh session on demand. Calling `SessionLocal()` is how you ask it for one.
- `expire_on_commit=False` — an object you just fetched or created stays readable after `commit()` without SQLAlchemy needing to re-fetch it from the database first. Without this, reading `account.balance` right after `await db.commit()` in `update_balance` would trigger a surprise extra database round-trip just to re-read a value that hasn't actually gone stale.

**4. `async def get_db()` — now a real database session, not a log** (in `app/dependencies.py`)

The code:

```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
```

What each part does:

- The overall shape — mechanically this is the exact same shape as doc 03's `get_db` yield dependency: everything before `yield` is setup, everything after is teardown, guaranteed to run via the `async with` block.
- `yield session` — what gets yielded now is a genuine, live `AsyncSession`, instead of a dict with a list in it.
- `async with SessionLocal() as session:` — opens the session before `yield`, and closes it automatically the moment the `async with` block exits. That happens right after the request finishes, whether it succeeded or raised an error.

**5. `get_account_or_404` — a dependency with its own dependency** (in `app/dependencies.py`)

The code:

```python
async def get_account_or_404(account_id: int, db: AsyncSession = Depends(get_db)):
    from app.models import Account

    account = await db.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account
```

What each part does:

- `db: AsyncSession = Depends(get_db)` in its own parameter list — this is new since doc 03: a dependency function can itself declare `Depends(...)`, exactly like a route function can.
- How FastAPI runs it — the same way either way. Before `get_account_or_404` can run, FastAPI first runs *its* dependency (`get_db`), hands the result in, and only then calls `get_account_or_404` itself.
- Why this matters — dependencies chaining into other dependencies like this is completely ordinary in a real app. It's exactly how a 404-check dependency gets access to the same live database session the route itself is using, instead of needing its own separate, disconnected one.

**6. `await db.get(Account, account_id)`** (in `get_account_or_404` above, and in `create_transfer`)

The code:

```python
account = await db.get(Account, account_id)
if account is None:
    raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
```

What each part does:

- `db.get(Account, account_id)` — SQLAlchemy's shorthand for "fetch one row by primary key". It's equivalent to `select(Account).where(Account.id == account_id)`, just shorter to write for the single most common case.
- What it returns — either a real `Account` instance (an actual Python object, with real attributes) or `None` if no row has that id.
- `if account is None:` — this is exactly what the check right after it is testing.

**7. `select(...)`, `.offset(...)`, `.limit(...)` and `.scalars().all()`** (in `list_accounts`, `app/routers/accounts.py`)

The code:

```python
result = await db.execute(select(Account).offset(pagination.skip).limit(pagination.limit))
return result.scalars().all()
```

What each part does:

- `select(Account)` — builds a query object: SQLAlchemy's own Python representation of a `select * from accounts` statement, not a raw string.
- `.offset(...)` / `.limit(...)` — chain onto it the exact same way `OFFSET` / `LIMIT` would in SQL itself.
- `await db.execute(...)` — actually runs it and gets back a `Result` object.
- `.scalars()` — unwraps that into "just the `Account` objects themselves" (instead of a more generic row-of-columns shape).
- `.all()` — pulls every one of them into an actual Python list.

**8. `db.add(...)` / `await db.commit()` / `await db.refresh(...)`** (in `create_account`, `app/routers/accounts.py`)

The code:

```python
account = Account(holder=account_in.holder, balance=account_in.balance)
db.add(account)
await db.commit()
await db.refresh(account)
return account
```

What each part does:

- `db.add(account)` — stages a brand-new object to be inserted. It doesn't touch the database yet.
- `await db.commit()` — what actually sends the `INSERT` and makes it permanent.
- `await db.refresh(account)` — re-reads the object's current state *from the database* afterward. It's specifically needed here because `id` is auto-generated by the database itself (SQLite/Postgres assign it on insert), so the Python object doesn't actually know its own `id` until you ask the database what it decided.

**9. `response_model=AccountOut` with `from_attributes=True`** (in `app/routers/accounts.py`)

The code:

```python
class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


@router.get("/{account_id}", response_model=AccountOut)
async def get_account(account: Account = Depends(get_account_or_404)):
    return account
```

What each part does:

- What's different from docs 01–03 — every response model there was built from a plain dict or a Pydantic model already shaped like the output. Here, every route returns a real SQLAlchemy `Account` object instead.
- The problem — Pydantic, by default, only knows how to read dict-style data (`some_dict["holder"]`), not object attributes (`some_account.holder`).
- `model_config = ConfigDict(from_attributes=True)` — the one extra setting that tells Pydantic "also allow reading this model's fields off of a plain object's attributes".
- Without it — FastAPI would raise an error trying to serialize an `Account` ORM object through `AccountOut` at all.

**`app/main.py` — the `lifespan` function, explained from scratch.** This is the one piece of `main.py` that isn't about routes at all:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
```

### Simple version

`lifespan` is the app's "opening and closing routine". Everything written **before** `yield` runs exactly once, when the app starts, before it accepts its very first request. Everything written **after** `yield` runs exactly once, when the app is shutting down. The `yield` itself stands for the whole time in between: the app is open and serving requests.

In this app the opening routine does one job: make sure the `accounts` table exists in the database. `Base.metadata.create_all` looks at every model class (here only `Account`), checks whether its table is already in the database, and creates any that are missing. Without this, the very first request that tries to save an account would fail, because there would be no table to save it into. There's nothing after `yield` here, because this app has nothing to clean up when it closes.

### Real-life example

A shop's daily routine. Before the shutters go up in the morning, the shopkeeper checks that the shelves are in place and builds any shelf that's missing. That's the code before `yield`. Then the shop is open all day and customers come and go. That's the `yield`. At closing time the shopkeeper locks up. That would be code after `yield`. The shelves are checked only once each morning, not once per customer, and shelves that are already there are left alone, not torn down and rebuilt.

### Real-world use case

Anything an app needs ready *before* the first request, and only once: creating missing tables (this doc), opening a connection to a cache or message queue, loading a machine-learning model into memory, reading a big config file. The code after `yield` is where the matching clean-up goes: closing those connections, flushing logs. In a real production app, tables are normally created by Alembic migrations (doc 05) rather than `create_all`, because `create_all` only ever creates *missing* tables and never changes a table that already exists. For a learning app like this one, `create_all` at startup is the simplest way to make sure the table is there.

### Technical deep dive — every line, proven for real

- `@asynccontextmanager` (from Python's built-in `contextlib`) turns a function with one `yield` in it into something that can be "entered" and "exited", the same thing a `with` block does. Entering runs the code up to `yield`; exiting runs the code after it. FastAPI expects `lifespan` to be exactly this shape.
- `async def lifespan(app: FastAPI)` — FastAPI calls this function itself and passes in the app object. You never call it yourself.
- `async with engine.begin() as conn:` opens one connection from the engine and starts a transaction on it. When the `async with` block ends without an error, the transaction is committed (made permanent) and the connection is given back.
- `await conn.run_sync(Base.metadata.create_all)` — `create_all` is an ordinary (non-async) SQLAlchemy function, and it doesn't know how to talk through an async connection. `run_sync` is SQLAlchemy's adapter: it hands `create_all` a connection it *can* use, while the actual database work still goes through the async driver. Calling `create_all` directly, without `run_sync`, fails for real:

```
Base.metadata.create_all(conn)   # conn is an AsyncConnection
AttributeError: 'AsyncConnection' object has no attribute '_run_ddl_visitor'
```

- `yield` — the app is now open. FastAPI waits here for the whole life of the server.
- `app = FastAPI(..., lifespan=lifespan)` — this is how FastAPI knows the function exists at all. Without `lifespan=lifespan`, it would never run.

To see all of this happen, the same `lifespan` was run in a small SQLite copy of this app, with three `print` lines added and SQLAlchemy's `echo=True` setting switched on, which prints every SQL statement SQLAlchemy sends to the database:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    print(">>> lifespan: startup code running (before yield)")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print(">>> lifespan: startup finished, app now accepts requests")
    yield
    print(">>> lifespan: shutdown code running (after yield)")
```

Real server log, first start (no database file existed yet), then one `POST /accounts`, then Ctrl+C:

```
INFO:     Started server process [153]
INFO:     Waiting for application startup.
>>> lifespan: startup code running (before yield)
2026-12-02 19:57:23,788 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-02 19:57:23,788 INFO sqlalchemy.engine.Engine PRAGMA main.table_info("accounts")
2026-12-02 19:57:23,788 INFO sqlalchemy.engine.Engine [raw sql] ()
2026-12-02 19:57:23,789 INFO sqlalchemy.engine.Engine PRAGMA temp.table_info("accounts")
2026-12-02 19:57:23,789 INFO sqlalchemy.engine.Engine [raw sql] ()
2026-12-02 19:57:23,790 INFO sqlalchemy.engine.Engine
CREATE TABLE accounts (
    id INTEGER NOT NULL,
    holder VARCHAR(50) NOT NULL,
    balance DOUBLE NOT NULL,
    PRIMARY KEY (id)
)

2026-12-02 19:57:23,790 INFO sqlalchemy.engine.Engine [no key 0.00018s] ()
2026-12-02 19:57:23,792 INFO sqlalchemy.engine.Engine COMMIT
>>> lifespan: startup finished, app now accepts requests
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8200 (Press CTRL+C to quit)
2026-12-02 19:57:23,939 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-02 19:57:23,940 INFO sqlalchemy.engine.Engine INSERT INTO accounts (holder, balance) VALUES (?, ?)
2026-12-02 19:57:23,940 INFO sqlalchemy.engine.Engine [generated in 0.00032s] ('Ravi', 5000.0)
2026-12-02 19:57:23,941 INFO sqlalchemy.engine.Engine COMMIT
2026-12-02 19:57:23,942 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-02 19:57:23,944 INFO sqlalchemy.engine.Engine SELECT accounts.id, accounts.holder, accounts.balance
FROM accounts
WHERE accounts.id = ?
2026-12-02 19:57:23,944 INFO sqlalchemy.engine.Engine [generated in 0.00030s] (1,)
2026-12-02 19:57:23,947 INFO sqlalchemy.engine.Engine ROLLBACK
INFO:     127.0.0.1:40116 - "POST /accounts HTTP/1.1" 201 Created
INFO:     Shutting down
INFO:     Waiting for application shutdown.
>>> lifespan: shutdown code running (after yield)
INFO:     Application shutdown complete.
INFO:     Finished server process [153]
```

Reading it top to bottom: `Waiting for application startup.` is uvicorn calling `lifespan`. The two `PRAGMA ... table_info("accounts")` lines are `create_all` asking SQLite "does a table called `accounts` exist?" The answer was no, so it sent `CREATE TABLE accounts (...)`. The columns in that statement come straight from the `Account` model: `id` as the primary key, `holder VARCHAR(50)`, `balance`. `COMMIT` is `engine.begin()` making it permanent. Only after all of that does uvicorn print `Application startup complete.` and start accepting requests, which is why the `INSERT` that follows works. (The `ROLLBACK` near the end is only the session closing after the `SELECT` that `refresh` ran; nothing is undone, because the `INSERT` was already committed.) On Ctrl+C, uvicorn runs the code after `yield` before the process ends.

Real server log, second start (the database file and the table already existed), then Ctrl+C:

```
INFO:     Started server process [159]
INFO:     Waiting for application startup.
>>> lifespan: startup code running (before yield)
2026-12-02 19:57:26,483 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-12-02 19:57:26,484 INFO sqlalchemy.engine.Engine PRAGMA main.table_info("accounts")
2026-12-02 19:57:26,484 INFO sqlalchemy.engine.Engine [raw sql] ()
2026-12-02 19:57:26,484 INFO sqlalchemy.engine.Engine COMMIT
>>> lifespan: startup finished, app now accepts requests
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8200 (Press CTRL+C to quit)
INFO:     Shutting down
INFO:     Waiting for application shutdown.
>>> lifespan: shutdown code running (after yield)
INFO:     Application shutdown complete.
INFO:     Finished server process [159]
```

The same `PRAGMA` check ran, found the table, and **no** `CREATE TABLE` was sent. That's why running `create_all` on every startup is safe: it only fills in what's missing.

### Connecting back
Nothing about *how routes work*, *how dependencies chain*, or *how validation happens* changed from doc 03 — every one of those mechanics is identical. What changed is what's sitting behind `Depends(get_db)`: a dict that lives only as long as the Python process, versus a real `AsyncSession` talking to a real database file (or server) that survives a restart. The entire rest of this doc is really just "now that the session is real, here's what you can actually do with it."

---

## 3. The TestClient gotcha this doc surfaced for real

**Why this section is in a SQLAlchemy doc at all.** Every output shown in this doc was captured by sending requests with `TestClient`, and this is the first doc in the series where the app needs something set up *before* its first request: the `accounts` table, created by `lifespan` (explained at the end of [section 2](#2-the-extended-demo-app)). In docs 01–03 the data lived in a Python dict, there was no `lifespan` at all, so it didn't matter how `TestClient` was used. The moment a real database arrived, it did. The very first attempt to verify this doc's code failed with a real error because of exactly that:

```
sqlalchemy.exc.ProgrammingError: (sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) relation "accounts" does not exist
[SQL: INSERT INTO accounts (holder, balance) VALUES ($1::VARCHAR, $2::FLOAT) RETURNING accounts.id]
```

"Relation" is just Postgres's own word for a table, so this means "there is no table called `accounts`". On SQLite the exact same mistake shows up as `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: accounts` instead — different wording per engine, same root cause.

### Simple version

`TestClient` is a pretend browser that lives inside your Python code. It sends requests straight into your FastAPI app without starting a real server, which makes it handy for checking routes and writing tests.

There are two ways to create one, and they are not the same:

- `with TestClient(app) as client:` opens the app properly. Entering the `with` block runs the startup half of `lifespan` (creating the table); leaving the block runs the shutdown half.
- `client = TestClient(app)` gives you a client that can send requests, but the app was never "opened", so `lifespan` never runs. The routes exist, but the table they need was never created, so the first request that touches the database fails.

### Real-life example

Back to the shop. `with TestClient(app)` is a test customer who comes in through the front door at opening time: the morning routine runs first, the shelves are there, then they shop. A plain `TestClient(app)` is a test customer let in through the back door before the shop was ever opened. The counters and the till (the routes) are all there, but nobody did the morning routine, so the shelf they ask for doesn't exist yet.

### Real-world use case

This mistake has a sneaky side that makes it easy to miss. If the database file already has the `accounts` table from an earlier run, the wrong version *works* on your own machine, because the table is already sitting there. It then fails on a teammate's laptop, or in an automated test run on a fresh database, where nothing has created the table yet. That's why doc 10's `client` test fixture is written as `with TestClient(app) as c:`, and why every request captured for this doc uses the `with` form.

### Technical deep dive — both versions, run for real

Same small SQLite app and the same `lifespan` with prints as at the end of [section 2](#2-the-extended-demo-app) (SQL echo switched off this time), starting each run with no database file.

The wrong version:

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
print("TestClient created (no with block)")
r = client.post("/accounts", json={"holder": "Ravi", "balance": 5000})
print(r.status_code, r.json())
```

Real output (the start and the end; the middle is a long traceback):

```
TestClient created (no with block)
Traceback (most recent call last):
...
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: accounts
[SQL: INSERT INTO accounts (holder, balance) VALUES (?, ?)]
[parameters: ('Ravi', 5000.0)]
(Background on this error at: https://sqlalche.me/e/21/e3q8)
```

Not a single `>>> lifespan` line was printed. Startup never ran, so `CREATE TABLE` was never sent, and the `INSERT` had no table to go into.

The right version:

```python
from fastapi.testclient import TestClient
from app.main import app

with TestClient(app) as client:
    print("inside the with block")
    r = client.post("/accounts", json={"holder": "Ravi", "balance": 5000})
    print(r.status_code, r.json())
print("with block finished")
```

Real output:

```
>>> lifespan: startup code running (before yield)
>>> lifespan: startup finished, app now accepts requests
inside the with block
201 {'id': 1, 'holder': 'Ravi', 'balance': 5000.0}
>>> lifespan: shutdown code running (after yield)
with block finished
```

The order of these lines is the whole explanation. Entering the `with` block ran the startup half of `lifespan` *first* (table created), then the code inside the block ran and the `POST` got a `201`, then leaving the block ran the shutdown half. Under the hood, entering the block (`TestClient.__enter__`) is what sends the app the "start up now" signal, the same signal uvicorn sends when a real server starts, and leaving it (`__exit__`) sends "shut down now", the same signal uvicorn sends on Ctrl+C.

And the sneaky part, proven: running the wrong version again *after* the right version had already created the table:

```
TestClient created (no with block)
201 {'id': 2, 'holder': 'Ravi', 'balance': 5000.0}
```

It "works", and `id` is `2` because the row from the previous run is still in the file. `lifespan` still never ran; the table was simply left over from before. On a fresh database, the same code fails again.

### Connecting back

`lifespan` is the shop's morning routine, and `with TestClient(app)` is the test customer who comes in through the front door after it. Nothing about routes, dependencies or SQLAlchemy queries is different between the two versions above; the only difference is whether the app was ever opened. That's why this section lives in the SQLAlchemy doc: a database table is the first thing in this series that has to exist before the first request, and `lifespan` is where this app creates it.

---

## Interview questions

1. What's the actual difference between how FastAPI runs a `def` route versus an `async def` route?
2. Why did two concurrent `/slow-async-blocking` requests take 2 seconds total, when each one only sleeps for 1 second?
3. If `async def` doesn't automatically make a route faster, what problem is it actually solving?
4. What would happen if `get_db` used a synchronous database driver (like plain `psycopg2`) instead of an async one (`asyncpg`), inside an `async def` route?
5. What does `Base.metadata.create_all` actually do, and why does it need every model to inherit from the same `Base`?
6. Why does a dependency need to be allowed to have its own `Depends(...)` in its parameters? What would doc 03's `get_account_or_404` have had to do without this, now that accounts live in a real database?
7. What's the difference between `db.add(account)` and `await db.commit()` — why are they two separate steps?
8. Why is `await db.refresh(account)` needed after creating a new row, when `account` already has every field you set on it?
9. What does `from_attributes=True` actually change about how a Pydantic model works?
10. If the exact same `models.py`/`dependencies.py`/routers ran against both SQLite and PostgreSQL with only the connection string changed, what does that tell you about what SQLAlchemy's actual job is?

## Practice questions

Attempt these yourself first — copy this doc's [section 2](#2-the-extended-demo-app) app into your own `D:\interview prep\fast_api` folder (`pip install sqlalchemy asyncpg`, and a running local PostgreSQL server per the note above — or `pip install aiosqlite` and the SQLite `DATABASE_URL` from the reference table if you'd rather skip installing Postgres), run it for real, and see what happens before checking anything.

1. **Add a `DELETE` route.** Add `DELETE /accounts/{account_id}` that deletes an account from the real database (`await db.delete(account)` then `await db.commit()`), reusing `get_account_or_404` for the 404 case. Confirm with real output that the account is gone from a subsequent `GET` on the same id, and that it's genuinely gone from the database itself (query it directly — `psql` if you're on Postgres, Python's `sqlite3` module if you're on SQLite — the way this doc did).
2. **Prove the blocking gotcha yourself, a second way.** Add a route that's `async def` but sleeps using plain `time.sleep(2)` instead of `await asyncio.sleep(2)`. Fire two concurrent requests at it (reuse this doc's timing-proof approach) and capture the real total wall-clock time. Then fix it to use `await asyncio.sleep(2)` and capture the real total time again, showing the before/after difference for real.
3. **Add a second table and a real foreign key.** Add a `Transaction` model (`id`, `account_id` as a foreign key to `accounts.id`, `amount`) to `models.py`, and a route that creates one. Confirm with real output that creating a transaction for a non-existent `account_id` either fails (if you add a foreign-key constraint) or succeeds silently (if you don't) — and explain in writing which behavior you'd actually want for a real finance app, and why.
4. **Make `list_accounts` filter by a query parameter.** Add an optional `holder: str | None = None` query parameter to `list_accounts`, and when it's provided, filter the SQL query itself (`select(Account).where(Account.holder == holder)`) rather than filtering the Python list afterward. Capture real output for both "no filter" and "filtered" calls, and explain in writing why filtering inside the SQL query is better than fetching everything and filtering it in Python.
5. **Reproduce the `TestClient` lifespan gotcha yourself.** Write a tiny test script that calls `TestClient(app)` *without* the `with` block, and confirm you get the same real `OperationalError` this doc did. Then fix it with `with TestClient(app) as client:` and confirm it works. Explain in writing, in your own words, why skipping the `with` block specifically breaks table creation and nothing else about the app.

### How to run the practice code and test

Same two options as every doc before this one:

**Option A — `TestClient`, no server needed.** Remember the gotcha from [section 3](#3-the-testclient-gotcha-this-doc-surfaced-for-real) above — use the `with` form:
```python
if __name__ == "__main__":
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post("/accounts", json={"holder": "Test", "balance": 100.0})
        print("status:", response.status_code)
        print("body:", response.json())
```

**Option B — a real running server**, with `uvicorn app.main:app --reload` from the `fast_api` folder, then `curl` or `/docs`.

## How the output in this doc was actually captured

Every status code and response body in sections [1](#1-what-async-def-is-actually-for--and-the-one-way-it-goes-badly-wrong)-[3](#3-the-testclient-gotcha-this-doc-surfaced-for-real) came from one of two real runs, never guessed or reasoned out:

1. **The CRUD/database output** ([section 2](#2-the-extended-demo-app)) was captured with `with TestClient(app, raise_server_exceptions=True) as client:` against the exact code shown, pointed at a real, running PostgreSQL 16 server (`DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo"`) — every request was fired for real, and the final two `GET` calls were used specifically to prove the transfer's balance changes actually persisted. The database was then queried directly with `psql`, completely outside of FastAPI, to confirm the rows are genuinely sitting there, not just echoed back by the API.
2. **The async-vs-blocking timing proof** ([section 1](#1-what-async-def-is-actually-for--and-the-one-way-it-goes-badly-wrong)) required an actual running server, not `TestClient` — `TestClient` calls are handled synchronously one at a time, which can't demonstrate concurrent request handling at all. So a real `uvicorn` process was started, and a separate script fired two real HTTP requests at each of the three `/slow-*` routes *simultaneously*, from two separate threads, timing the total wall-clock duration for each pair with `time.perf_counter()`.
3. **The SQLite portability proof** reran the identical `models.py`/`dependencies.py`/routers against a local SQLite file instead, by changing only the `DATABASE_URL` string (Postgres's `asyncpg` driver swapped for SQLite's `aiosqlite` driver) — same requests, same results, confirming the ORM code itself has no engine-specific logic in it anywhere.

---

*When you've worked through these, share your code and the real output you captured. Once this one's checked off, say "next" and I'll build the next doc.*
