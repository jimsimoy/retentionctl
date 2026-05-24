# Automated File Retention Cleaner

A lightweight, zero-dependency Python script that automatically deletes files older than a configured retention period across one or more directories. Designed to run as a cron job on Linux servers.

## Features

- **Per-directory retention rules** — configure different retention periods for each directory
- **Exclusion rules** — skip specific filenames or file extensions
- **Dry-run mode** — preview what would be deleted without touching any files
- **Structured logging** — timestamped log file plus stdout output
- **No third-party dependencies** — Python stdlib only (`os`, `pathlib`, `json`, `logging`, `argparse`)

## Requirements

- Python 3.10+
- Linux/macOS server with cron

## Setup

1. Clone or copy this repository to your server:
   ```bash
   git clone <repo-url> /opt/server_scripts/automated-file-retention-cleaner
   cd /opt/server_scripts/automated-file-retention-cleaner
   ```

2. Copy the sample config and edit it for your environment:
   ```bash
   cp config.sample.json config.json
   nano config.json
   ```

3. Test with a dry run before going live:
   ```bash
   python3 automated-file-retention-cleaner.py --dry-run
   ```

## Configuration

`config.json` holds an array of directory rules. Copy from `config.sample.json`:

```json
{
  "directories": [
    {
      "path": "/path/to/uploads",
      "retention_days": 180,
      "description": "User uploads — 6 month retention",
      "exclusions": {
        "filenames": ["important.txt", ".gitkeep"],
        "extensions": [".conf", ".log"]
      }
    }
  ]
}
```

| Field | Type | Description |
|---|---|---|
| `path` | string | Absolute path to the directory to clean |
| `retention_days` | integer | Files older than this many days are deleted |
| `description` | string | Human-readable label shown in log output |
| `exclusions.filenames` | array | Exact filenames to never delete (case-insensitive) |
| `exclusions.extensions` | array | File extensions to never delete, e.g. `".conf"` (case-insensitive) |

The script walks directories **recursively**. Non-existent or non-directory paths are skipped with a warning.

## Usage

```bash
# Live run using default config.json
python3 automated-file-retention-cleaner.py

# Dry run — shows what would be deleted, deletes nothing
python3 automated-file-retention-cleaner.py --dry-run

# Use a custom config file
python3 automated-file-retention-cleaner.py --config /path/to/my-config.json

# Test config against the included tmp/ test directory
python3 automated-file-retention-cleaner.py --dry-run --config config.test.json
```

Logs are written to `retention-cleaner.log` in the script directory and to stdout.

## Cron Setup

See `cron.sample` for a ready-to-use cron entry. To schedule daily at 1:30 AM:

```bash
sudo cp cron.sample /etc/cron.d/retention-cleaner
sudo chmod 644 /etc/cron.d/retention-cleaner
```

Adjust the path and schedule in the file as needed.

## Testing

A `config.test.json` is included that points at `tmp/test_uploads/` — a safe sandbox directory. Run a dry run against it to verify the script works without risking real data:

```bash
python3 automated-file-retention-cleaner.py --dry-run --config config.test.json
```

The `tmp/test_uploads/keep_me.conf` file is excluded by extension (`.conf`) to demonstrate the exclusions feature.

## File Structure

```
automated-file-retention-cleaner/
├── automated-file-retention-cleaner.py   # Main script
├── config.sample.json                    # Template — copy to config.json
├── config.test.json                      # Test config pointing at tmp/
├── cron.sample                           # Sample cron.d entry
├── requirements.txt                      # No dependencies (stdlib only)
├── tmp/
│   └── test_uploads/                     # Safe test directory
│       ├── .gitkeep
│       └── keep_me.conf                  # Example excluded file
└── README.md
```

## Author

Jan Ivan Simoy — [jimsimoy@gmail.com](mailto:jimsimoy@gmail.com)

## License

MIT
