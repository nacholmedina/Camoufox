# Camoufox Testing Suite

Automated browser testing suite using Camoufox with advanced anti-detection features, proxy support, and cookie management for stealth web automation.

## Features

- 🦊 **Camoufox Browser Automation** - Stealth browser with built-in anti-detection
- 🔒 **Proxy Support** - Full proxy authentication with residential proxies
- 🍪 **Cookie Management** - Automated tracking cookie generation and manual WordPress auth cookie support
- 🎭 **Anti-Detection** - Human-like behavior, fingerprint rotation, WebRTC blocking
- 📸 **Screenshot Capture** - Automatic screenshots at key points
- 📊 **Detailed Reporting** - JSON reports with timestamps and results

## Main Script: `camoufox_working.py`

The primary working script with all anti-detection features enabled.

### Features:
- Random OS fingerprinting
- Human-like typing and mouse movements
- Realistic HTTP headers
- Cookie support for legitimate session appearance
- reCAPTCHA detection
- Comprehensive error handling

### Usage:
```bash
python camoufox_working.py
```

## Cookie Management

### Automated Tracking Cookies
Tracking cookies (HubSpot, Google Analytics, Clarity) can be generated automatically:
- They are set when visiting the site
- No login required
- Last for extended periods

### WordPress Authentication Cookie
- Required for authenticated access
- Cannot be generated automatically (blocked by reCAPTCHA)
- Must be extracted from existing logged-in session
- Typically valid for 14 days

### Cookie Scripts

**`extract_cookies.py`** - Extract cookies from browser session
```bash
# Extract tracking cookies only (no login needed)
python extract_cookies.py --no-login

# Extract all cookies after manual login
python extract_cookies.py --manual
```

**`cookie_analysis.py`** - Analyze cookie structure and validity
```bash
python cookie_analysis.py
```

**`auto_cookie_generator.py`** - Automated tracking cookie generation
```bash
python auto_cookie_generator.py
```

## Configuration

### Proxy Settings
Edit in `camoufox_working.py`:
```python
PROXY_ENABLED = True
PROXY_SERVER = "your-proxy-server.com:8000"
PROXY_USERNAME = "your-username"
PROXY_PASSWORD = "your-password"
```

### Login Credentials
```python
LOGIN_USERNAME = "your-email@example.com"
LOGIN_PASSWORD = "your-password"
```

### Cookies
Update `COOKIE_STRING` with your cookies:
```python
COOKIE_STRING = """cookie1=value1; cookie2=value2"""
```

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Camoufox with GeoIP (optional)
pip install camoufox[geoip]
```

## Anti-Detection Features

### Browser Configuration
- `humanize=True` - Human-like cursor movements
- `block_webrtc=True` - Prevents WebRTC leaks
- Random OS selection (Windows/macOS/Linux)
- Random screen/viewport sizes
- Exclude suspicious addons

### Behavioral Patterns
- Variable typing speed (50-250ms between keystrokes)
- Random mouse movements before interactions
- Realistic delays between actions
- Hover before clicking buttons
- Scroll to elements before interaction

### HTTP Headers
- Realistic Accept headers
- Accept-Language matching locale
- Sec-Fetch-* headers
- DNT (Do Not Track)
- Proper User-Agent

## Project Structure

```
camoufox-testing/
├── camoufox_working.py          # Main working script
├── extract_cookies.py           # Cookie extraction tools
├── cookie_analysis.py           # Cookie analysis utility
├── auto_cookie_generator.py     # Automated cookie generation
├── test_curl_cookies.py         # Test cookies from curl commands
├── COOKIE_GUIDE.md              # Detailed cookie guide
├── requirements.txt             # Python dependencies
└── README_CAMOUFOX.md           # This file
```

## Output

Test results are saved in `test_outputs/`:
- Screenshots: `camoufox_initial_*.png`, `camoufox_final_*.png`
- Reports: `camoufox_report_*.json`

## Known Limitations

1. **reCAPTCHA**: Automated login fails if reCAPTCHA blocks the attempt
2. **WordPress Cookie**: Must be extracted manually from existing session
3. **GeoIP**: Disabled by default due to proxy compatibility issues

## Troubleshooting

### Cookies Not Working
- Verify cookie format (name=value; name2=value2)
- Check cookie expiration dates
- Ensure cookies are URL-decoded properly

### Login Fails
- Check if reCAPTCHA is blocking (check screenshots)
- Verify credentials are correct
- Try with `RUN_HEADLESS = False` to see what's happening

### Proxy Issues
- Verify proxy credentials
- Check proxy server accessibility
- Try disabling proxy to isolate issues

## Security Notes

- Never commit passwords or sensitive credentials
- Use environment variables for production
- Rotate proxy credentials regularly
- Respect website terms of service

## License

For educational and authorized testing purposes only.

