# Travel Adviser Telegram Bot — Walkthrough

## What Was Built

A fully-structured Python Telegram bot project at `/home/vk/Documents/GitCode/TravelAdviser`

```
TravelAdviser/
├── main.py                  ← entry point (python main.py)
├── config.yaml              ← enable/disable providers here
├── .env.example             ← copy to .env, fill TELEGRAM_BOT_TOKEN
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
└── src/
    ├── config.py            ← YAML + .env loader → AppConfig
    ├── models.py            ← TravelOption Pydantic model
    ├── parser.py            ← parses "Chennai to Bangalore 2026-04-10"
    ├── aggregator.py        ← concurrent fetch, dedup, sort, tag
    ├── formatter.py         ← fixed-width Markdown table ≤4000 chars
    ├── utils.py             ← overnight-aware duration calc
    ├── bot.py               ← /start, /help, text query handlers
    └── providers/
        ├── base.py          ← abstract BaseProvider
        ├── redbus.py        ← 3 mock bus options
        ├── setc.py          ← 2 mock govt bus options
        └── irctc.py         ← 3 mock train options
```

## Test Results

**17 / 17 tests passed** (Python 3.13, pytest 8.3.3)

| Suite | Tests | Result |
|---|---|---|
| `test_parser.py` | 7 | ✅ All passed |
| `test_aggregator.py` | 5 | ✅ All passed |
| `test_formatter.py` | 5 | ✅ All passed |

```
============================= 17 passed in 0.17s ==============================
```

## Key Design Decisions

| Decision | Rationale |
|---|---|
| Providers are mocked | RedBus/SETC/IRCTC have no free public APIs; each `_mock_data()` is the only thing that changes when you plug in a real API |
| `asyncio.gather` | All providers queried concurrently — adding more providers doesn't increase latency |
| Dedup by `operator\|dep\|arr` | Catches same bus listed on multiple platforms |
| Fixed-width code-block table | Aligns perfectly in Telegram regardless of font |
| Pydantic 2.9.2 | Pinned to a release with prebuilt Python 3.13 wheels (avoids Rust build) |

## How to Run

```bash
cd /home/vk/Documents/GitCode/TravelAdviser
cp .env.example .env          # add your TELEGRAM_BOT_TOKEN
source .venv/bin/activate
python main.py
```

Then open your bot on Telegram and send:
```
Chennai to Bangalore 2026-04-10
```

## How to Add a Real Provider

1. Create `src/providers/myprovider.py` implementing `BaseProvider.fetch()`
2. Add `"myprovider": MyProvider` to `_PROVIDER_REGISTRY` in `aggregator.py`
3. Add an entry in `config.yaml`
