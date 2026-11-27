"""The application clock the requirements state, extracted without a model call.

Five of the six Arcbench Lite sites fix the instant the application and the evaluator start
at ("the shared application/evaluator clock 2026-07-19T08:00:00+08:00", "the fixed UTC time
2026-07-21T12:02:00Z"). Their scenarios depend on it: dates before it are in the past, seeded
unpaid orders still count down, a sale window starts on that day. An application built on the
machine clock looks broken to every test that runs later than that instant, and the host's own
tests, run at the real date, could never pass: one site was never accepted in 8 hours.
"""

import re

INSTANT = re.compile(r'\b(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}(?::\d{2})?)(Z|[+-]\d{2}:\d{2})')
ZONE = re.compile(r'\b((?:Africa|America|Antarctica|Asia|Atlantic|Australia|Europe|Indian|Pacific)/[A-Za-z_]+)\b')
CLOCK_WORD = re.compile(r'\bclocks?\b', re.IGNORECASE)
TIME_WORD = re.compile(r'\b(?:time|start(?:s|ed)? at|now)\b', re.IGNORECASE)
FIXED = re.compile(r'\b(?:fixed|frozen|constant|does not advance|never advances)\b', re.IGNORECASE)
ADVANCES = re.compile(r'\badvanc', re.IGNORECASE)


def sentences(text):
    return [part for part in re.split(r'(?<=[.;!?])\s+', text or '') if part.strip()]


def benchmark_clock(text):
    """{'start': ISO instant, 'timeZone': IANA name or UTC, 'advances': bool} or None.

    Only a sentence that presents the instant as the clock or the current time counts:
    "Missing timestamps use 2026-07-15T12:00:00Z" is a default value, not the clock."""
    parts = sentences(text)
    chosen = next((s for s in parts if INSTANT.search(s) and CLOCK_WORD.search(s)), None) \
        or next((s for s in parts if INSTANT.search(s) and TIME_WORD.search(s)), None)
    if chosen is None:
        return None
    date, time, offset = INSTANT.search(chosen).groups()
    if len(time) == 5:
        time += ':00'
    zone = ZONE.search(chosen) or ZONE.search(text or '')
    advances = bool(ADVANCES.search(chosen)) or not FIXED.search(chosen)
    return {'start': f'{date}T{time}{offset}', 'timeZone': zone.group(1) if zone else 'UTC', 'advances': advances}


def config_source(clock):
    """The TypeScript module the template's clock reads (backend/src/lib/clock-config.ts)."""
    value = 'null' if clock is None else (
        f'{{ start: "{clock["start"]}", timeZone: "{clock["timeZone"]}", advances: {str(clock["advances"]).lower()} }}')
    return ('// Written by the host from the requirements: the instant the application clock starts at, the time\n'
        '// zone of displayed dates, and whether the clock advances with elapsed time. null: the machine clock.\n'
        'export const CLOCK: { start: string; timeZone: string; advances: boolean } | null = ' + value + ';\n')
