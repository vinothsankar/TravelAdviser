# ✈️ Travel Adviser Bot

A Telegram bot that aggregates bus and train travel options from multiple providers (RedBus, SETC, IRCTC), normalizes and deduplicates them, and returns a clean sorted table.

## Features

- 🔌 **Multi-provider**: RedBus, SETC, IRCTC (configurable via `config.yaml`)
- ⚡ **Concurrent fetching**: all providers queried simultaneously
- 🔁 **Deduplication**: same route on same operator from multiple providers → shown once
- 🗂 **Sorted**: results by earliest departure time
- ⭐ **Cheapest** and ⚡ **Fastest** tags auto-applied
- 📱 **Telegram-optimised**: output ≤ 4000 chars, fixed-width table
- 🐳 **Docker-ready**

---

## Quick Start

### 1. Clone and set up

```bash
cd TravelAdviser
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env and set your TELEGRAM_BOT_TOKEN
```

Get a token from [@BotFather](https://t.me/BotFather) on Telegram.

### 3. Run

```bash
python main.py
```

### 4. Use the bot

Open your bot on Telegram and send:

```
Chennai to Bangalore 2026-04-10
```

The bot will respond with a formatted table of all available options.

---

## Configuration

Edit `config.yaml` to enable/disable providers:

```yaml
providers:
  redbus:
    enabled: true
    transport_type: bus
  setc:
    enabled: true
    transport_type: bus
  irctc:
    enabled: true      # set to false to disable trains
    transport_type: train
```

---

## Query Formats

All of these work:

| Format | Example |
|--------|---------|
| `<City> to <City> <date>` | `Chennai to Bangalore 2026-04-10` |
| `<City> -> <City> <date>` | `Mumbai -> Pune 2026-05-01` |
| `<City> → <City> <date>` | `Delhi → Agra 2026-06-15` |

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Docker Deployment

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f
```

---

## Project Structure

```
TravelAdviser/
├── main.py                  # Entry point
├── config.yaml              # Provider config
├── .env.example             # Token template
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── src/
    ├── config.py            # Config loader
    ├── models.py            # TravelOption Pydantic model
    ├── parser.py            # Query text parser
    ├── aggregator.py        # Fetch + merge + tag
    ├── formatter.py         # Telegram table renderer
    ├── bot.py               # Telegram handlers
    ├── utils.py             # Duration calculator
    └── providers/
        ├── base.py          # Abstract BaseProvider
        ├── redbus.py        # RedBus (mock → real API)
        ├── setc.py          # SETC/TNSTC (mock → real API)
        └── irctc.py         # IRCTC (mock → real API)
```

---

## Adding a New Provider

1. Create `src/providers/myprovider.py` implementing `BaseProvider`
2. Add it to `_PROVIDER_REGISTRY` in `src/aggregator.py`
3. Add an entry in `config.yaml` under `providers:`

That's it — no other changes needed.

---

## Replacing Mocks With Real APIs

Each provider has a `_mock_data()` method. Replace it with an actual HTTP call (e.g., using `httpx` or `aiohttp`). The `fetch()` contract doesn't change.

---

## Example Output

```
🚌🚆 Travel Options: Chennai → Bangalore on 2026-04-10

┌────────────┬──────────────────────┬─────┬─────┬────────┬───────┬──────────────────┬────────────────┐
│Provider    │Operator              │Dep  │Arr  │Dur     │Price  │Type              │Boarding        │
├────────────┼──────────────────────┼─────┼─────┼────────┼───────┼──────────────────┼────────────────┤
│irctc       │Shatabdi Express      │06:00│11:00│5h 00m  │₹1100  │AC Chair Car      │Chennai Central │⚡ Fastest
│redbus      │VRL Travels           │21:00│04:45│7h 45m  │₹950   │AC Seater         │Koyambedu       │
│setc        │TNSTC Express         │21:00│06:00│9h 00m  │₹520   │Non-AC            │Koyambedu       │⭐ Cheapest
```
