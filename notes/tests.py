"""The small tests behind the notes. Python 3.11+, no packages, no network.
Run: python3 tests.py            everything is made up: jobs, prompts, providers and times."""
import heapq, random, sqlite3, statistics, tempfile, threading, time, os


def same_message_twice(jobs=1000, claim=True, seed=1):
    """Every job reaches two workers, 0 to 4 ms apart. The paid work takes 2 ms. How many jobs are paid twice?"""
    path = os.path.join(tempfile.mkdtemp(), "jobs.db")
    setup = sqlite3.connect(path)
    setup.execute("pragma journal_mode=wal")
    setup.execute("create table job (id integer primary key, status text)")
    setup.executemany("insert into job values (?, 'new')", [(i,) for i in range(jobs)])
    setup.commit()
    paid, lock, rnd = [0] * jobs, threading.Lock(), random.Random(seed)
    gaps = [rnd.uniform(0, 0.004) for _ in range(jobs)]

    def worker(ids, second):
        db = sqlite3.connect(path, timeout=30, isolation_level=None)
        for i in ids:
            gate[i % lanes].wait()
            if second:
                time.sleep(gaps[i])
            if claim:
                mine = db.execute("update job set status='running' where id=? and status='new'", (i,)).rowcount == 1
            else:
                mine = db.execute("select status from job where id=?", (i,)).fetchone()[0] == "new"
            if mine:
                time.sleep(0.002)                       # the paid work
                with lock:
                    paid[i] += 1
                db.execute("update job set status='done' where id=?", (i,))

    lanes = 8
    gate = [threading.Barrier(2) for _ in range(lanes)]
    threads = [threading.Thread(target=worker, args=(range(n, jobs, lanes), s)) for n in range(lanes) for s in (False, True)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    return {"paid once": paid.count(1), "paid twice": paid.count(2), "never": paid.count(0)}


def prompt_against_itself(cases=20, tries=1, rounds=20000, seed=1):
    """The same prompt is tested twice. 15 cases pass 98% of the time, 5 pass 70%. How often does it look changed?"""
    rnd, odds = random.Random(seed), ([0.98] * 3 + [0.70]) * (cases // 4)
    def run():                                          # a case counts as passed if most of its tries pass
        return [sum(rnd.random() < p for _ in range(tries)) * 2 > tries for p in odds]
    better = broken = 0
    for _ in range(rounds):
        a, b = run(), run()
        better += abs(sum(a) - sum(b)) >= 2
        broken += any(x and not y for x, y in zip(a, b))
    return {"score moved by 2 or more": better / rounds, "at least one case 'broke'": broken / rounds}


def prompt_with_recheck(rounds=20000, extra=10, gap=4, real_drop=None, seed=1):
    """One try for each case. Only the cases that changed run 10 more times with both prompts.
    real_drop: one steady case (98%) falls to this pass rate with the new prompt. Is it found?"""
    rnd, odds = random.Random(seed), ([0.98] * 3 + [0.70]) * 5
    new = odds[:] if real_drop is None else [real_drop] + odds[1:]
    passes = lambda p, n: sum(rnd.random() < p for _ in range(n))
    alarms = found = runs = 0
    for _ in range(rounds):
        hits = []
        for k, (p, q) in enumerate(zip(odds, new)):
            if passes(p, 1) and not passes(q, 1):       # it looks broken
                runs += 2 * extra
                if passes(p, extra) - passes(q, extra) >= gap:
                    hits.append(k)
        found += 0 in hits
        alarms += any(k or real_drop is None for k in hits)
    return {"false alarm": alarms / rounds, "real break found": None if real_drop is None else found / rounds, "extra runs": runs / rounds}


def outage(retries=1, breaker=False, seed=1):
    """One question a second for 30 minutes. The first model is down from minute 10 to 20 and fails after 2 s.
    A good answer takes 4 s from the first model and 5 s from the second."""
    events, waits, calls, recent, open_until = [(float(t), t, 0) for t in range(1800)], [], 0, [], -1.0
    heapq.heapify(events)
    while events:
        now, start, tried = heapq.heappop(events)
        during = 600 <= start < 1200
        if breaker and now < open_until:
            if during: waits.append(now - start + 5)
            continue
        if 600 <= now < 1200:
            calls += 1
            recent = [t for t in recent if now - t < 30] + [now]
            if breaker and len(recent) >= 5:
                open_until = now + 30                   # skip this model for 30 s, then let calls test it again
                recent = recent[-4:]
            if tried < retries:
                heapq.heappush(events, (now + 2, start, tried + 1))
            elif during:
                waits.append(now + 2 - start + 5)
        elif during:
            waits.append(now - start + 4)
    return {"middle wait": statistics.median(waits), "longest wait": max(waits), "calls to the broken model": calls}


def long_task(steps=20, fail=0.05, transient=0.3, clear_error=True):
    """5% of steps fail. 30% of failures pass by themselves, 70% are a wrong input that fails again unchanged.
    With a clear error the agent repairs 9 of 10 wrong inputs."""
    still = fail * (transient * fail + (1 - transient) * (0.1 if clear_error else 1.0))
    return (1 - still) ** steps


def cache_marker(requests=200, stable=6000, changing=800, write=1.25, read=0.1):
    """Input cost in tokens at full price. Writing to the cache costs 1.25 times as much, reading 0.1 times.
    The changing part holds the current time, so a cached prefix that includes it is never the same twice."""
    no_cache = requests * (stable + changing)
    after_the_time = requests * (stable + changing) * write
    after_the_stable_part = stable * write + (requests - 1) * stable * read + requests * changing
    return {"no cache": no_cache, "marker after the time": round(after_the_time), "marker after the stable part": round(after_the_stable_part)}


def errors_that_talk():
    """Six ordinary mistakes in a script that reads gym members. Which error messages repeat a member's data?"""
    import datetime, json
    member = {"name": "Mia Berg", "phone": "555-0142", "paid": "12,50", "joined": "31/02/2026"}
    scripts = {
        "a number with a comma": lambda: float(member["paid"]),
        "columns in the wrong order": lambda: int(member["name"]),
        "a date that does not exist": lambda: datetime.datetime.strptime(member["joined"], "%d/%m/%Y"),
        "a look-up by name": lambda: {"Tom Vale": 1}[member["name"]],
        "a phone number as a list position": lambda: [1, 2][int(member["phone"].replace("-", ""))],
        "a missing column": lambda: member["email"],
    }
    seen = {}
    for what, script in scripts.items():
        try:
            script()
        except Exception as error:
            seen[what] = (type(error).__name__, str(error), any(v in str(error) for v in member.values()))
    return seen


if __name__ == "__main__":
    print("same message twice, read then work:", same_message_twice(claim=False))
    print("same message twice, claim first:   ", same_message_twice(claim=True))
    for n in (1, 3, 5, 9):
        print(f"prompt against itself, {n} tries:", prompt_against_itself(tries=n))
    print("only changed cases again:", prompt_with_recheck())
    print("the same, one case really broke (98% to 20%):", prompt_with_recheck(real_drop=0.2))
    for r, b in ((3, False), (1, False), (1, True)):
        print(f"outage, {r} retries, breaker {b}:", outage(r, b))
    print("20 steps, no retry:            ", round(0.95 ** 20, 3))
    print("20 steps, retry, vague error:  ", round(long_task(clear_error=False), 3))
    print("20 steps, retry, clear error:  ", round(long_task(), 3))
    print("cache marker:", cache_marker())
    for what, (kind, text, leaks) in errors_that_talk().items():
        print("error:", what, "|", kind, "|", text, "| repeats data:", leaks)
