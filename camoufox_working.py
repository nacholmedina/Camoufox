#!/usr/bin/env python3
"""
Camoufox Raincatcher Login Tester - Working Version
Removed geoip to avoid dependency issues
"""

import time
import random
import json
import os
from datetime import datetime
from typing import Dict
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION - UPDATE THESE VALUES
# ============================================================================

# Proxy Configuration
PROXY_ENABLED = True
PROXY_SERVER = "la.residential.rayobyte.com:8000"
PROXY_USERNAME = "hradhak1981_gmail_com-dc"
PROXY_PASSWORD = "qNSFkFtqiPJOXH2X0hT"

# Login Configuration - UPDATE PASSWORD HERE!
TARGET_URL = "https://raincatcher.com/listings/"
LOGIN_USERNAME = "m.wainstein@thesiscapital.com"
LOGIN_PASSWORD = "Thesis2024!"  # <-- REPLACE WITH YOUR ACTUAL PASSWORD

# Selectors
SELECTORS = {
    "username": "#username-689",
    "password": "#user_password-689",
    "submit": "#um-submit-btn"
}

# Browser Settings
RUN_HEADLESS = True  # Set to False to see browser
TAKE_SCREENSHOTS = True

# Cookies to set for more legitimate session
# Format: name=value; name2=value2 (from browser dev tools)
# Cookie string from curl - tracking cookies only (no WordPress auth cookie)
# Decoded from your curl commands - testing if these work
COOKIE_STRING = """_gcl_au=1.1.978309630.1767126927; _gid=GA1.2.926133086.1767126927; _gat=1; _clck=1ww75rm%5E2%5Eg2a%5E0%5E2190; __hstc=15157673.f7f2ca5932cfd48c2256729e95c9838d.1766415135835.1767126475602.1767126928635.8; hubspotutk=f7f2ca5932cfd48c2256729e95c9838d; __hssrc=1; _ga_3JDEY9639Y=GS2.1.s1767126926$o1$g1$t1767126938$j48$l0$h382030603; _ga=GA1.1.1879660323.1767126927; _clsk=10aiuwe%5E1767126938427%5E4%5E1%5Ez.clarity.ms%2Fcollect; __hssc=15157673.2.1767126928635"""
USE_COOKIES = True  # Set to True to use cookies, False to skip

# ============================================================================
# CAMOUFOX IMPLEMENTATION
# ============================================================================

def human_delay(min_sec: float = 0.5, max_sec: float = 2.0):
    """Add human-like random delay"""
    delay = random.uniform(min_sec, max_sec)
    time.sleep(delay)

def parse_cookies(cookie_string: str, domain: str = "raincatcher.com") -> list:
    """Parse cookie string and convert to Playwright cookie format"""
    cookies = []
    if not cookie_string:
        return cookies
    
    # Split by semicolon to get individual cookies
    cookie_pairs = cookie_string.split(';')
    
    for cookie_pair in cookie_pairs:
        cookie_pair = cookie_pair.strip()
        if not cookie_pair:
            continue
        
        # Split name and value (only on first =)
        if '=' in cookie_pair:
            name, value = cookie_pair.split('=', 1)
            name = name.strip()
            value = value.strip()
            
            if name and value:
                # Create cookie object for Playwright
                cookie = {
                    'name': name,
                    'value': value,
                    'domain': domain,
                    'path': '/',
                    # Set expiration to 1 year from now (cookies might expire, adjust as needed)
                    'expires': int(time.time()) + (365 * 24 * 60 * 60)
                }
                cookies.append(cookie)
    
    return cookies

def set_cookies(page, cookies: list, domain: str = "raincatcher.com"):
    """Set cookies on the page"""
    if not cookies:
        return
    
    try:
        # Navigate to domain first to set cookies (required by browsers)
        page.goto(f"https://{domain}", wait_until='domcontentloaded', timeout=10000)
        human_delay(0.5, 1.0)
        
        # Set cookies - try different API methods
        try:
            # Try Playwright API (context.add_cookies)
            context = page.context if hasattr(page, 'context') else None
            if context:
                context.add_cookies(cookies)
            else:
                # Fallback: set via JavaScript
                for cookie in cookies:
                    page.evaluate(f'''
                        document.cookie = "{cookie['name']}={cookie['value']}; domain={cookie['domain']}; path={cookie['path']}; max-age={cookie.get('expires', 31536000)}";
                    ''')
        except AttributeError:
            # Try alternative: use JavaScript to set cookies
            for cookie in cookies:
                try:
                    page.evaluate(f'''
                        document.cookie = "{cookie['name']}={cookie['value']}; domain=.{cookie['domain']}; path={cookie['path']}; max-age=31536000";
                    ''')
                except Exception as js_error:
                    logger.warning(f"[WARNING] Failed to set cookie {cookie['name']}: {js_error}")
        
        logger.info(f"[OK] Set {len(cookies)} cookies for domain {domain}")
        
        # Log cookie names for debugging
        cookie_names = [c['name'] for c in cookies]
        logger.info(f"[OK] Cookie names: {', '.join(cookie_names[:5])}{'...' if len(cookie_names) > 5 else ''}")
        
    except Exception as e:
        logger.warning(f"[WARNING] Failed to set cookies: {e}")
        # Continue without cookies - not critical

def test_with_camoufox() -> Dict:
    """Test using Camoufox - working configuration"""
    from camoufox.sync_api import Camoufox
    
    result = {
        "browser": "Camoufox",
        "success": False,
        "timestamp": datetime.now().isoformat(),
        "error": None,
        "details": {}
    }
    
    logger.info("Initializing Camoufox browser...")
    
    try:
        # Advanced Camoufox configuration for maximum undetectability
        config = {
            'headless': RUN_HEADLESS,
            'humanize': True,  # Most important - adds human-like behavior
            'block_webrtc': True,  # Prevents WebRTC leaks
            'block_images': False,  # Load images for more realistic browsing
            'os': random.choice(['windows', 'macos', 'linux']),  # Randomize OS fingerprint
            'exclude_addons': ['webcompat'],  # Remove suspicious addons
        }
        
        # Add proxy if enabled (must be before geoip)
        if PROXY_ENABLED:
            config['proxy'] = {
                'server': f'http://{PROXY_SERVER}',
                'username': PROXY_USERNAME,
                'password': PROXY_PASSWORD
            }
            logger.info(f"Proxy configured: {PROXY_SERVER}")
        
        # Enable geoip for better fingerprint matching with proxy location
        # This spoofs geolocation to match the proxy IP location
        # Note: Must be after proxy configuration
        # WARNING: There appears to be a compatibility issue with geoip+proxy in some Camoufox versions
        # Disabled by default - set ENABLE_GEOIP = True to try enabling it
        ENABLE_GEOIP = False  # Set to True to enable (may cause 'is_set' error)
        if ENABLE_GEOIP:
            try:
                import geoip2
                config['geoip'] = True  # Spoofs IP geolocation to match proxy
                logger.info("[OK] GeoIP enabled for better fingerprint spoofing")
            except ImportError:
                logger.warning("[WARNING] GeoIP not available (install: pip install camoufox[geoip])")
                logger.warning("[WARNING] Continuing without GeoIP - fingerprint may not match proxy location")
            except Exception as e:
                logger.warning(f"[WARNING] Could not enable GeoIP: {e}")
        else:
            logger.info("[INFO] GeoIP disabled due to potential compatibility issues with proxy")
            logger.info("[INFO] Other anti-detection features (random OS, screen size, etc.) are still active")
        
        # Launch Camoufox - use context manager directly
        # Note: When using context manager, Camoufox returns a browser that supports new_page()
        with Camoufox(**config) as browser:
            logger.info("[OK] Camoufox browser launched successfully")
            
            # Create new page - try both method names
            try:
                page = browser.new_page()
                logger.info("[OK] New page created")
            except AttributeError:
                try:
                    page = browser.newPage()
                    logger.info("[OK] New page created (using newPage)")
                except Exception as page_error:
                    logger.error(f"[ERROR] Failed to create page: {page_error}")
                    raise
            except Exception as page_error:
                logger.error(f"[ERROR] Failed to create page: {page_error}")
                raise
            
            # Set realistic HTTP headers to match fingerprint
            try:
                page.set_extra_http_headers({
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Accept-Encoding": "gzip, deflate, br",
                    "DNT": "1",
                    "Connection": "keep-alive",
                    "Upgrade-Insecure-Requests": "1",
                    "Sec-Fetch-Dest": "document",
                    "Sec-Fetch-Mode": "navigate",
                    "Sec-Fetch-Site": "none",
                    "Cache-Control": "max-age=0"
                })
                logger.info("[OK] Realistic HTTP headers set")
            except:
                try:
                    page.setExtraHTTPHeaders({
                        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                        "Accept-Language": "en-US,en;q=0.9",
                        "DNT": "1",
                        "Upgrade-Insecure-Requests": "1"
                    })
                except:
                    logger.warning("[WARNING] Could not set extra headers")
            
            # Set cookies before navigation for more legitimate session
            if USE_COOKIES and COOKIE_STRING:
                logger.info("Setting cookies for legitimate session appearance...")
                try:
                    cookies = parse_cookies(COOKIE_STRING, domain="raincatcher.com")
                    if cookies:
                        set_cookies(page, cookies, domain="raincatcher.com")
                except Exception as cookie_error:
                    logger.warning(f"[WARNING] Could not set cookies: {cookie_error}")
                    logger.warning("[WARNING] Continuing without cookies...")
            
            # Navigate to target URL
            logger.info(f"Navigating to {TARGET_URL}")
            try:
                page.goto(TARGET_URL, wait_until='networkidle')
            except Exception as nav_error:
                if 'is_set' in str(nav_error):
                    logger.error(f"[ERROR] Navigation failed with geoip/proxy conflict: {nav_error}")
                    logger.error("[ERROR] This appears to be a Camoufox geoip/proxy compatibility issue")
                    raise Exception("Camoufox GeoIP with proxy is causing conflicts. Try disabling GeoIP or updating Camoufox.")
                raise
            
            # Wait for page to fully load with more realistic timing
            logger.info("Waiting for page to load completely...")
            human_delay(4, 7)  # Longer initial wait
            
            # Simulate human-like mouse movements before interacting
            try:
                for _ in range(random.randint(2, 4)):
                    x = random.randint(100, 1200)
                    y = random.randint(100, 800)
                    page.mouse.move(x, y)
                    human_delay(0.2, 0.5)
                logger.info("[OK] Simulated human-like mouse movements")
            except:
                logger.warning("[WARNING] Mouse movement API not available")
            
            # Take initial screenshot
            if TAKE_SCREENSHOTS:
                os.makedirs("test_outputs", exist_ok=True)
                initial_screenshot = f"test_outputs/camoufox_initial_{int(time.time())}.png"
                try:
                    page.screenshot(path=initial_screenshot)
                except:
                    page.screenshot(initial_screenshot)
                logger.info(f"Initial screenshot saved: {initial_screenshot}")
                result["details"]["initial_screenshot"] = initial_screenshot
            
            # Fill username field
            logger.info("Looking for username field...")
            try:
                # Wait for username field - FIXED: use wait_for_selector()
                try:
                    page.wait_for_selector(SELECTORS["username"], timeout=10000)
                except:
                    page.waitForSelector(SELECTORS["username"], timeout=10000)
                logger.info("Username field found, filling...")
                
                # Click and clear field first
                try:
                    page.click(SELECTORS["username"])
                except:
                    # Try with different parameter format
                    page.click(selector=SELECTORS["username"])
                human_delay(0.2, 0.5)
                
                # Clear field and type with more human-like behavior
                try:
                    # Triple-click to select all, then delete
                    page.click(SELECTORS["username"], click_count=3)
                    human_delay(0.1, 0.3)
                    try:
                        page.keyboard.press("Delete")
                    except:
                        page.keyboard.press("Backspace")
                    human_delay(0.2, 0.4)
                    
                    # Type with variable human-like delays (slower for realism)
                    for i, char in enumerate(LOGIN_USERNAME):
                        try:
                            page.keyboard.type(char)
                        except:
                            # Try alternative typing method
                            try:
                                page.type(SELECTORS["username"], char)
                            except:
                                page.fill(SELECTORS["username"], LOGIN_USERNAME[:i+1])
                                break
                        # Variable typing speed - sometimes slower, sometimes faster
                        if i % 3 == 0:
                            time.sleep(random.uniform(0.08, 0.25))  # Longer pause occasionally
                        else:
                            time.sleep(random.uniform(0.05, 0.18))  # Normal typing speed
                    
                    logger.info(f"[OK] Username entered with human-like typing: {LOGIN_USERNAME}")
                except Exception as e:
                    # Ultimate fallback - use fill() but trigger events
                    try:
                        page.fill(SELECTORS["username"], LOGIN_USERNAME)
                        # Trigger input event to make it seem more realistic
                        page.evaluate(f'''
                            const field = document.querySelector('{SELECTORS["username"]}');
                            if (field) {{
                                field.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                field.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            }}
                        ''')
                        logger.info(f"[OK] Username entered via fill() with events: {LOGIN_USERNAME}")
                    except:
                        logger.error(f"[ERROR] Could not fill username field: {e}")
                
            except Exception as e:
                logger.error(f"Failed to fill username with selector: {e}")
                # Try JavaScript as fallback
                try:
                    page.evaluate(f'''
                        const field = document.querySelector('{SELECTORS["username"]}');
                        if (field) {{
                            field.value = '{LOGIN_USERNAME}';
                            field.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        }}
                    ''')
                    logger.info("Username filled via JavaScript")
                except:
                    logger.error("Could not fill username field")
            
            human_delay(0.5, 1)
            
            # Fill password field
            logger.info("Looking for password field...")
            try:
                # Click password field
                try:
                    page.click(SELECTORS["password"])
                except:
                    page.click(selector=SELECTORS["password"])
                human_delay(0.2, 0.5)
                
                # Fill password with human-like typing behavior
                try:
                    # Clear field
                    page.click(SELECTORS["password"], click_count=3)
                    human_delay(0.1, 0.3)
                    try:
                        page.keyboard.press("Delete")
                    except:
                        page.keyboard.press("Backspace")
                    human_delay(0.2, 0.4)
                    
                    # Type password with realistic human typing patterns
                    for i, char in enumerate(LOGIN_PASSWORD):
                        try:
                            page.keyboard.type(char)
                        except:
                            try:
                                page.type(SELECTORS["password"], char)
                            except:
                                # Last resort - fill remaining
                                page.fill(SELECTORS["password"], LOGIN_PASSWORD[:i+1])
                                break
                        # More variable typing for password (people type passwords slower/carefully)
                        if i % 2 == 0:
                            time.sleep(random.uniform(0.1, 0.3))  # Slower for passwords
                        else:
                            time.sleep(random.uniform(0.08, 0.2))
                    
                    logger.info("[OK] Password entered with human-like typing")
                except Exception as e:
                    # Fallback - use fill with events
                    try:
                        page.fill(SELECTORS["password"], LOGIN_PASSWORD)
                        page.evaluate(f'''
                            const field = document.querySelector('{SELECTORS["password"]}');
                            if (field) {{
                                field.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                field.dispatchEvent(new Event('change', {{ bubbles: true }}));
                            }}
                        ''')
                        logger.info("[OK] Password entered via fill() with events")
                    except:
                        logger.error(f"[ERROR] Could not fill password field: {e}")
                
            except Exception as e:
                logger.error(f"Failed to fill password with selector: {e}")
                # Try JavaScript as fallback
                try:
                    page.evaluate(f'''
                        const field = document.querySelector('{SELECTORS["password"]}');
                        if (field) {{
                            field.value = '{LOGIN_PASSWORD}';
                            field.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        }}
                    ''')
                    logger.info("Password filled via JavaScript")
                except:
                    logger.error("Could not fill password field")
            
            # Wait before submitting (humans review before clicking)
            human_delay(1.5, 3.0)
            
            # Take screenshot before clicking submit
            if TAKE_SCREENSHOTS:
                pre_submit_screenshot = f"test_outputs/camoufox_pre_submit_{int(time.time())}.png"
                try:
                    page.screenshot(path=pre_submit_screenshot)
                except:
                    page.screenshot(pre_submit_screenshot)
                logger.info(f"Pre-submit screenshot: {pre_submit_screenshot}")
            
            # Check for and handle reCAPTCHA if present
            try:
                # Wait a bit for reCAPTCHA to load
                human_delay(1, 2)
                recaptcha_found = False
                try:
                    # Check if reCAPTCHA is visible
                    recaptcha_selectors = [
                        'iframe[src*="recaptcha"]',
                        'div.g-recaptcha',
                        '.g-recaptcha',
                        '[data-sitekey]'
                    ]
                    for selector in recaptcha_selectors:
                        try:
                            element = page.query_selector(selector)
                            if element:
                                recaptcha_found = True
                                logger.warning(f"[WARNING] reCAPTCHA detected with selector: {selector}")
                                # Wait a bit longer for reCAPTCHA to fully load
                                human_delay(2, 4)
                                break
                        except:
                            continue
                except:
                    pass
            except:
                pass
            
            # Click submit button with human-like behavior
            logger.info("Looking for submit button...")
            try:
                # Scroll to button first (humans scroll to see what they're clicking)
                try:
                    page.evaluate(f'''
                        document.querySelector('{SELECTORS["submit"]}')?.scrollIntoView({{
                            behavior: 'smooth',
                            block: 'center'
                        }});
                    ''')
                    human_delay(0.5, 1.0)
                except:
                    pass
                
                # Hover first for human-like behavior
                try:
                    page.hover(SELECTORS["submit"])
                    human_delay(0.5, 1.0)  # Longer hover like humans do
                except:
                    pass
                
                # Small mouse movement before click
                try:
                    page.mouse.move(
                        random.randint(-5, 5),
                        random.randint(-5, 5)
                    )
                    human_delay(0.1, 0.3)
                except:
                    pass
                
                # Click submit
                try:
                    page.click(SELECTORS["submit"])
                except:
                    page.click(selector=SELECTORS["submit"])
                logger.info("[OK] Submit button clicked with human-like behavior")
                
            except Exception as e:
                logger.error(f"Failed to click submit with selector: {e}")
                # Try JavaScript click
                try:
                    page.evaluate(f'''
                        const button = document.querySelector('{SELECTORS["submit"]}');
                        if (button) {{
                            button.click();
                        }}
                    ''')
                    logger.info("Submit clicked via JavaScript")
                except:
                    logger.error("Could not click submit button")
            
            # Wait for response (longer wait to allow reCAPTCHA processing if present)
            logger.info("Waiting for login response...")
            human_delay(5, 8)  # Longer wait for more realistic behavior
            
            # Get current URL - FIXED: use url property not url() method
            try:
                current_url = page.url
            except:
                try:
                    current_url = page.url()
                except:
                    current_url = str(page.evaluate("window.location.href"))
            logger.info(f"Current URL after login: {current_url}")
            
            # Get page title - FIXED: try calling as method first, then use evaluate
            try:
                page_title = page.title()
            except:
                try:
                    page_title = str(page.evaluate("document.title"))
                except:
                    try:
                        page_title = str(page.title)
                    except:
                        page_title = "Unable to retrieve page title"
            logger.info(f"Page title: {page_title}")
            result["details"]["page_title"] = str(page_title)
            
            # Take final screenshot
            if TAKE_SCREENSHOTS:
                final_screenshot = f"test_outputs/camoufox_final_{int(time.time())}.png"
                try:
                    page.screenshot(path=final_screenshot)
                except:
                    page.screenshot(final_screenshot)
                logger.info(f"Final screenshot saved: {final_screenshot}")
                result["details"]["final_screenshot"] = final_screenshot
            
            # Check for success indicators
            success_indicators = [
                "dashboard" in current_url.lower(),
                "listings" in current_url.lower() and "login" not in current_url.lower(),
                "welcome" in current_url.lower(),
                "account" in current_url.lower(),
                "business-listings" in current_url.lower()
            ]
            
            if any(success_indicators):
                result["success"] = True
                logger.info("[SUCCESS] Login appears successful!")
            else:
                # Check if we're still on login page
                if "login" in current_url.lower():
                    logger.warning("[WARNING] Still on login page - check credentials")
                    result["details"]["login_failed_reason"] = "Still on login page after submit"
                else:
                    logger.info(f"[REDIRECT] Redirected to: {current_url}")
                    result["success"] = True  # Assume success if we navigated away from login
            
            result["details"]["final_url"] = current_url
            result["details"]["proxy_used"] = PROXY_ENABLED
            
            # Close page
            page.close()
            logger.info("Page closed")
            
    except Exception as e:
        logger.error(f"Camoufox test failed: {str(e)}")
        result["error"] = str(e)
        
        # Provide detailed error info
        import traceback
        result["details"]["traceback"] = traceback.format_exc()
    
    return result


def install_missing_dependencies():
    """Try to install missing dependencies"""
    import subprocess
    import sys
    
    print("\n[INSTALL] Installing missing dependencies...")
    try:
        # Install geoip extra
        subprocess.check_call([sys.executable, "-m", "pip", "install", "camoufox[geoip]"])
        print("[OK] GeoIP extra installed")
        return True
    except:
        print("[WARNING] Could not install geoip extra, continuing without it")
        return False


def main():
    """Main execution"""
    print("=" * 70)
    print("CAMOUFOX RAINCATCHER LOGIN TESTER")
    print("=" * 70)
    print(f"Target URL: {TARGET_URL}")
    print(f"Username: {LOGIN_USERNAME}")
    print(f"Password: {'*' * len(LOGIN_PASSWORD) if LOGIN_PASSWORD != '***********' else 'NOT SET!'}")
    print(f"Proxy: {'Enabled' if PROXY_ENABLED else 'Disabled'}")
    print(f"Mode: {'Headless' if RUN_HEADLESS else 'Visible'}")
    print("-" * 70)
    
    # Check if password is set
    if LOGIN_PASSWORD == "***********":
        print("\n[WARNING] Password not set!")
        import getpass
        user_input = getpass.getpass("Enter password (or press Enter to skip): ").strip()
        if user_input:
            globals()['LOGIN_PASSWORD'] = user_input
        else:
            print("[WARNING] Continuing with default password (test will likely fail)")
    
    # Check Camoufox installation
    try:
        import camoufox
        print(f"\n[OK] Camoufox is installed")
    except ImportError:
        print("\n[ERROR] Camoufox not installed!")
        print("Install with: pip install camoufox")
        return
    
    print("\n" + "-" * 70)
    print("Starting Camoufox test...")
    print("-" * 70 + "\n")
    
    # Run test
    result = test_with_camoufox()
    
    # If failed due to geoip, offer to install
    if result.get("error") and "geoip" in str(result["error"]).lower():
        print("\n[WARNING] GeoIP feature not available (not critical for testing)")
        print("To enable GeoIP, run: pip install camoufox[geoip]")
        print("Continuing without GeoIP feature...\n")
    
    # Display results
    print("\n" + "=" * 70)
    print("TEST RESULTS")
    print("=" * 70)
    print(f"Browser: {result['browser']}")
    
    if result["success"]:
        print("[SUCCESS] Login test completed!")
    else:
        print("[FAILED] Login test did not complete successfully")
    
    print(f"\nTimestamp: {result['timestamp']}")
    
    if result["error"]:
        print(f"\nError: {result['error']}")
        # Don't show full traceback in main output, it's in the report
    
    if result.get("details"):
        print("\nDetails:")
        for key, value in result["details"].items():
            if key != "traceback":  # Skip traceback in console output
                print(f"  • {key}: {value}")
    
    # Save results
    os.makedirs("test_outputs", exist_ok=True)
    report_file = f"test_outputs/camoufox_report_{int(time.time())}.json"
    
    # Clean up traceback and ensure all values are JSON-serializable
    if "traceback" in result.get("details", {}):
        del result["details"]["traceback"]
    
    # Convert all detail values to strings to ensure JSON serialization
    if "details" in result:
        cleaned_details = {}
        for key, value in result["details"].items():
            if isinstance(value, (str, int, float, bool, type(None))):
                cleaned_details[key] = value
            else:
                cleaned_details[key] = str(value)
        result["details"] = cleaned_details
    
    with open(report_file, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"\n[REPORT] Full report saved to: {report_file}")
    
    # Suggestions
    if not result["success"]:
        print("\n[TROUBLESHOOTING] Suggestions:")
        print("  1. Verify your password is correct")
        print("  2. Try with headless=False to see what's happening")
        print("  3. Check if the selectors have changed on the website")
        print("  4. Try disabling proxy to isolate network issues")
    
    print("=" * 70)
    
    return result


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
