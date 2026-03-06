# Unity Asset Collector

Automatically collect all free assets from the [Greater China Unity Assets](https://vanquish3r.github.io/greater-china-unity-assets/) repository to your Unity Asset Store library before the March 31, 2026 delisting deadline.

## What It Does

This tool uses Selenium to automate the process of collecting 250+ free Unity assets to your "My Assets" section on the Unity Asset Store. Instead of manually clicking through each asset one by one, this script handles the entire process automatically:

- Logs into your Unity account
- Iterates through all free assets
- Clicks "Add to My Assets" for each asset
- Accepts Terms of Service modals
- Tracks progress and retries failed assets

## Prerequisites

- **Python 3.7+**
- **One of the following browsers:**
  - Microsoft Edge (recommended)
  - Google Chrome
  - Brave Browser
- **Selenium & WebDriver Manager** (installed via pip)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/Zsadigzade/Unity-Asset-Collector
cd Unity-Asset-Collector
```

2. Install dependencies:
```bash
pip install selenium webdriver-manager requests
```

3. Create your configuration file:
```bash
cp config.example.json config.json
```

4. Edit `config.json` and add your credentials:
```json
{
  "unity_email": "your_email@example.com",
  "unity_password": "your_password",
  "browser": "edge",
  "headless_mode": false,
  "debug_mode": false,
  "auto_confirm": false,
  "output_directory": "./unity_assets",
  "max_wait_time": 10,
  "delay_between_assets": 1
}
```

## Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| `unity_email` | string | Your Unity account email (optional if already logged in) |
| `unity_password` | string | Your Unity account password (optional if already logged in) |
| `browser` | string | Browser to use: `"edge"`, `"chrome"`, or `"brave"` |
| `headless_mode` | boolean | Run browser in headless mode (no UI) |
| `debug_mode` | boolean | Enable debug mode (saves screenshots of each asset) |
| `auto_confirm` | boolean | Skip confirmation prompt and start automation immediately |
| `output_directory` | string | Directory to store asset data and progress |
| `max_wait_time` | number | Max seconds to wait for page elements (default: 10) |
| `delay_between_assets` | number | Delay in seconds between adding assets (default: 1) |

## Usage

1. Make sure you're logged into the Unity Asset Store in your selected browser, OR provide credentials in `config.json`

2. Run the automation:
```bash
python unity_auto_collector.py
```

3. The script will:
   - Fetch all 250+ free assets
   - Show a summary of what will be collected
   - Ask for confirmation to start
   - Begin collecting assets to your library
   - Display progress in real-time
   - Save progress after each asset

4. If interrupted, simply run the script again—it will continue from where it left off

## Progress Tracking

The script maintains progress in `unity_assets/auto_progress.json`:
- **collected**: Assets successfully collected to your library
- **failed**: Assets that encountered errors (will retry next run)
- **skipped**: Assets already in your library
- **total_free**: Total number of free assets available

## How It Works

```
1. Initialize WebDriver (Edge/Chrome/Brave)
2. Login to Unity Asset Store (if credentials provided)
3. Fetch list of 250+ free assets from API
4. For each asset:
   a. Navigate to asset page
   b. Click "Add to My Assets" button
   c. Wait for Terms of Service modal
   d. Find and click "Accept" button (with multiple XPath fallbacks)
   e. Wait 10 seconds for confirmation
   f. Save progress
5. Display summary of results
```

## Features

✓ Fully automated — no manual browser interaction required
✓ Resume support — interrupted runs pick up where they left off
✓ Progress persistence — track which assets have been collected
✓ Multiple XPath selectors — robust modal detection for Accept button
✓ Browser flexibility — works with Edge, Chrome, or Brave
✓ Debug mode — screenshot capture for troubleshooting
✓ Respectful — 1-3 second delays between requests

## Troubleshooting

### "Could not reach host" error
- Ensure you have internet connection
- WebDriver may need manual download if behind a proxy

### Only some assets are being added
- Run the script again—it will retry failed assets
- Check `auto_progress.json` to see which ones failed and which were collected
- Enable `debug_mode` in config.json to see screenshots

### "No Terms of Service modal found"
- Some assets may not require ToS acceptance
- The script waits 3 seconds anyway if no modal appears
- This is normal and not an error

### Assets show as "already owned"
- The asset was previously added to your library
- These are tracked in the `skipped` list
- Not counted as failures

### Browser not found
- Ensure your selected browser is installed
- Check that the browser executable path is standard (C:\Program Files\...)
- Try switching to a different browser in config.json

## Security Note

⚠️ **Never commit `config.json` to version control** — it contains your credentials!

The `.gitignore` file is configured to prevent accidental credential leaks. Always keep `config.json` private.

## Deadline

Assets will be delisted on **March 31, 2026**. Run this script before then to preserve your collection!

## License

MIT

## Acknowledgments

Asset list sourced from [Greater China Unity Assets](https://github.com/vanquish3r/greater-china-unity-assets) by vanquish3r
