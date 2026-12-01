"""Does the provider honour the reasoning levels? (diagnostic, a few cheap requests)

Sends the same small problem at each reasoning level and prints the reasoning tokens, the output tokens and
the time of each answer. If low, medium and high give about the same reasoning tokens, the provider ignores
the level and loop.draft_reasoning / loop.repair_reasoning change nothing.

    uv run python scripts/probe_reasoning.py [--env-file .env] [--levels low,medium,high] [--repeat 2]

The key comes from the settings file or the environment (OPENAI_API_KEY), as for main.py; it is never printed.
"""
import argparse
import asyncio
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from infrastructure.runtime.config import load_profile  # noqa: E402
from infrastructure.runtime.messages import Message  # noqa: E402
from infrastructure.runtime.model import OpenAIModel, ProviderError  # noqa: E402

# A problem whose answer needs some steps, so that a higher level has room to think more.
PROBLEM = ('A booking site sells seats on 3 flights. Flight A has 4 seats at 120, flight B 2 seats at 95, flight C '
    '5 seats at 150. Each account may buy at most 2 seats per flight and at most 5 seats in all. Three accounts '
    'buy greedily, cheapest seat first, one seat at a time, taking turns (account 1, 2, 3, 1, ...) until no '
    'purchase is possible. How much does each account pay in total? Answer with three numbers only.')


async def probe(settings, level, repeat):
    model = OpenAIModel(replace(settings, reasoning=level))
    rows = []
    try:
        for _ in range(repeat):
            started = time.monotonic()
            try:
                response = await model.respond([Message('user', PROBLEM)], [])
            except ProviderError as error:
                rows.append((level, None, None, round(time.monotonic() - started, 1), str(error)[:120]))
                continue
            usage = response.usage
            rows.append((level, usage.reasoning_tokens, usage.output_tokens, round(time.monotonic() - started, 1),
                (response.content or '').strip().replace('\n', ' ')[:60]))
    finally:
        await model.aclose()
    return rows


async def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--env-file', type=Path, default=ROOT / '.env')
    parser.add_argument('--profile', type=Path, default=ROOT / 'profiles' / 'arcbench-app' / 'config.yaml')
    parser.add_argument('--levels', default='low,medium,high')
    parser.add_argument('--repeat', type=int, default=2)
    args = parser.parse_args()
    profile = load_profile(args.profile, env_file=args.env_file if args.env_file.is_file() else None)
    if not profile.llm.api_key:
        raise SystemExit('OPENAI_API_KEY is not set (settings file or environment)')
    print(f'model {profile.llm.model}, {args.repeat} request(s) per level')
    print(f'{"level":<8} {"reasoning":>9} {"output":>7} {"seconds":>8}  answer')
    for level in [level.strip() for level in args.levels.split(',') if level.strip()]:
        for level_name, reasoning, output, seconds, answer in await probe(profile.llm, level, args.repeat):
            print(f'{level_name:<8} {str(reasoning):>9} {str(output):>7} {seconds:>8}  {answer}')


if __name__ == '__main__':
    asyncio.run(main())
