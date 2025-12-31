#!/usr/bin/env python3
"""
Cookie Extractor - Extract cookies from a browser session after login
This script helps you extract cookies from a real browser session or from Camoufox
"""

import json
import time
from typing import Dict, List
from camoufox.sync_api import Camoufox
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
TARGET_URL = "https://raincatcher.com/listings/"
LOGIN_URL = "https://raincatcher.com/login/"
USERNAME = "m.wainstein@thesiscapital.com"
PASSWORD = "Thesis2024!"  # Update with your password

SELECTORS = {
    "username": "#username-689",
    "password": "#user_password-689",
    "submit": "#um-submit-btn"
}

def extract_cookies_from_page(page, domain: str = "raincatcher.com") -> str:
    """
    Extract all cookies from the current page and format as cookie string
    Returns: cookie string in format 'name=value; name2=value2'
    """
    try:
        # Get cookies from context
        cookies = page.context.cookies()
        
        # Filter cookies for the domain
        domain_cookies = [c for c in cookies if domain in c.get('domain', '') or f'.{domain}' in c.get('domain', '')]
        
        if not domain_cookies:
            # Try JavaScript method as fallback
            cookie_string = page.evaluate("() => document.cookie")
            logger.info(f"[INFO] Extracted cookies via JavaScript: {len(cookie_string)} chars")
            return cookie_string
        
        # Format as cookie string
        cookie_pairs = []
        for cookie in domain_cookies:
            name = cookie.get('name', '')
            value = cookie.get('value', '')
            if name and value:
                cookie_pairs.append(f"{name}={value}")
        
        cookie_string = "; ".join(cookie_pairs)
        logger.info(f"[OK] Extracted {len(domain_cookies)} cookies for domain {domain}")
        
        # Log cookie names
        cookie_names = [c.get('name', '') for c in domain_cookies]
        logger.info(f"[INFO] Cookie names: {', '.join(cookie_names)}")
        
        return cookie_string
        
    except Exception as e:
        logger.error(f"[ERROR] Failed to extract cookies: {e}")
        # Fallback: try JavaScript
        try:
            cookie_string = page.evaluate("() => document.cookie")
            return cookie_string
        except:
            return ""

def extract_cookies_without_login(headless: bool = False) -> Dict:
    """
    Extract tracking cookies WITHOUT logging in (no reCAPTCHA needed)
    Gets: HubSpot, Google Analytics, Clarity cookies
    Does NOT get: WordPress auth cookie (requires login)
    """
    result = {
        "success": False,
        "cookies": "",
        "cookie_list": [],
        "error": None,
        "method": "no_login"
    }
    
    logger.info("=" * 70)
    logger.info("COOKIE EXTRACTOR - Extracting tracking cookies (NO LOGIN)")
    logger.info("=" * 70)
    logger.info("This will get tracking cookies but NOT the WordPress auth cookie")
    logger.info("Tracking cookies: HubSpot, Google Analytics, Clarity")
    logger.info("-" * 70)
    logger.info(f"Target URL: {TARGET_URL}")
    logger.info(f"Mode: {'Headless' if headless else 'Visible'}")
    logger.info("-" * 70)
    
    try:
        config = {
            'headless': headless,
            'humanize': True,
            'block_webrtc': True,
        }
        
        with Camoufox(**config) as browser:
            page = browser.new_page()
            
            # Visit homepage first (triggers initial cookies)
            logger.info("Step 1: Visiting homepage...")
            page.goto("https://raincatcher.com/", wait_until='networkidle')
            time.sleep(3)  # Wait for tracking scripts
            
            # Visit login page with redirect (matches your curl - triggers all cookies)
            logger.info("Step 2: Visiting login page (like your curl requests)...")
            login_url = "https://raincatcher.com/login/?redirect_to=https%3A%2F%2Fraincatcher.com%2Fbusiness-listings%2F"
            page.goto(login_url, wait_until='networkidle')
            time.sleep(5)  # Wait for all tracking scripts to execute
            
            # Simulate prefetch/hover behavior (like your second curl)
            logger.info("Step 3: Simulating hover/prefetch...")
            try:
                # Trigger prefetch-like behavior
                page.evaluate("""
                    // Trigger any events that might set cookies
                    const link = document.querySelector('a[href*="login"]');
                    if (link) {
                        link.dispatchEvent(new MouseEvent('mouseover', {bubbles: true}));
                    }
                """)
                time.sleep(2)
            except:
                pass
            
            # Extract cookies
            logger.info("Extracting cookies...")
            cookie_string = extract_cookies_from_page(page, domain="raincatcher.com")
            
            if cookie_string:
                result["success"] = True
                result["cookies"] = cookie_string
                
                # Get detailed cookie list
                try:
                    cookies = page.context.cookies()
                    result["cookie_list"] = [
                        {
                            "name": c.get('name'),
                            "value": c.get('value'),
                            "domain": c.get('domain'),
                            "path": c.get('path'),
                        }
                        for c in cookies if 'raincatcher.com' in c.get('domain', '')
                    ]
                    
                    # Check if we have auth cookie
                    auth_cookies = [c for c in result["cookie_list"] if 'wordpress_logged_in' in c.get('name', '')]
                    if not auth_cookies:
                        logger.warning("[WARNING] No WordPress auth cookie found (requires login)")
                        logger.info("[INFO] You'll need to add the auth cookie manually from a logged-in session")
                    
                except:
                    pass
                
                logger.info("=" * 70)
                logger.info("TRACKING COOKIES EXTRACTED (No login required!)")
                logger.info("=" * 70)
            else:
                result["error"] = "No cookies extracted"
            
    except Exception as e:
        logger.error(f"[ERROR] Cookie extraction failed: {e}")
        result["error"] = str(e)
    
    return result

def extract_cookies_from_browser(headless: bool = False) -> Dict:
    """
    Launch browser, login, and extract cookies (requires passing reCAPTCHA)
    Gets: ALL cookies including WordPress auth cookie
    """
    result = {
        "success": False,
        "cookies": "",
        "cookie_list": [],
        "error": None,
        "method": "with_login"
    }
    
    logger.info("=" * 70)
    logger.info("COOKIE EXTRACTOR - Extracting cookies AFTER LOGIN")
    logger.info("=" * 70)
    logger.info("WARNING: This requires passing reCAPTCHA if it appears!")
    logger.info("For tracking cookies only (no login), use --no-login flag")
    logger.info("-" * 70)
    logger.info(f"Target URL: {TARGET_URL}")
    logger.info(f"Login URL: {LOGIN_URL}")
    logger.info(f"Mode: {'Headless' if headless else 'Visible (you can watch the process)'}")
    logger.info("-" * 70)
    
    try:
        config = {
            'headless': headless,
            'humanize': True,
            'block_webrtc': True,
        }
        
        with Camoufox(**config) as browser:
            page = browser.new_page()
            
            # Navigate to login page
            logger.info(f"Navigating to login page: {LOGIN_URL}")
            page.goto(LOGIN_URL, wait_until='networkidle')
            time.sleep(2)
            
            # Fill login form
            logger.info("Filling login form...")
            page.fill(SELECTORS["username"], USERNAME)
            time.sleep(0.5)
            page.fill(SELECTORS["password"], PASSWORD)
            time.sleep(1)
            
            # Click submit
            logger.info("Submitting login form...")
            page.click(SELECTORS["submit"])
            time.sleep(5)  # Wait for login to complete
            
            # Check if we're logged in
            current_url = page.url
            logger.info(f"Current URL after login: {current_url}")
            
            if "login" in current_url.lower():
                logger.warning("[WARNING] Still on login page - login may have failed")
                logger.warning("[WARNING] Check credentials or reCAPTCHA")
            else:
                logger.info("[OK] Successfully logged in!")
            
            # Navigate to target page to ensure all cookies are set
            logger.info(f"Navigating to target page: {TARGET_URL}")
            page.goto(TARGET_URL, wait_until='networkidle')
            time.sleep(3)  # Wait for all cookies to be set
            
            # Extract cookies
            logger.info("Extracting cookies...")
            cookie_string = extract_cookies_from_page(page, domain="raincatcher.com")
            
            if cookie_string:
                result["success"] = True
                result["cookies"] = cookie_string
                
                # Also get detailed cookie list
                try:
                    cookies = page.context.cookies()
                    result["cookie_list"] = [
                        {
                            "name": c.get('name'),
                            "value": c.get('value'),
                            "domain": c.get('domain'),
                            "path": c.get('path'),
                            "expires": c.get('expires')
                        }
                        for c in cookies if 'raincatcher.com' in c.get('domain', '')
                    ]
                except:
                    pass
                
                logger.info("=" * 70)
                logger.info("COOKIE EXTRACTION SUCCESSFUL!")
                logger.info("=" * 70)
            else:
                result["error"] = "No cookies extracted"
                logger.error("[ERROR] No cookies were extracted")
            
            # Keep browser open if not headless so user can inspect
            if not headless:
                logger.info("\n[INFO] Browser will stay open for 30 seconds so you can inspect...")
                logger.info("[INFO] Press Ctrl+C to close early")
                try:
                    time.sleep(30)
                except KeyboardInterrupt:
                    logger.info("[INFO] Closing browser...")
            
    except Exception as e:
        logger.error(f"[ERROR] Cookie extraction failed: {e}")
        result["error"] = str(e)
        import traceback
        result["traceback"] = traceback.format_exc()
    
    return result

def extract_cookies_manual(headless: bool = False) -> Dict:
    """
    Extract cookies from a browser session where user logs in manually
    User logs in, solves reCAPTCHA manually, then script extracts cookies
    """
    result = {
        "success": False,
        "cookies": "",
        "cookie_list": [],
        "error": None,
        "method": "manual"
    }
    
    logger.info("=" * 70)
    logger.info("MANUAL COOKIE EXTRACTION")
    logger.info("=" * 70)
    logger.info("Steps:")
    logger.info("1. Browser will open")
    logger.info("2. You login manually (solve reCAPTCHA if needed)")
    logger.info("3. Navigate to any page")
    logger.info("4. Press Enter in this terminal to extract cookies")
    logger.info("5. Browser will close")
    logger.info("-" * 70)
    
    try:
        config = {
            'headless': headless,
            'humanize': True,
            'block_webrtc': True,
        }
        
        with Camoufox(**config) as browser:
            page = browser.new_page()
            
            # Navigate to login page
            logger.info(f"Opening login page: {LOGIN_URL}")
            page.goto(LOGIN_URL, wait_until='networkidle')
            
            if not headless:
                logger.info("\n" + "=" * 70)
                logger.info("MANUAL LOGIN REQUIRED")
                logger.info("=" * 70)
                logger.info("1. Login manually in the browser window")
                logger.info("2. Solve reCAPTCHA if it appears")
                logger.info("3. Wait until you're logged in")
                logger.info("4. Navigate to any page (listings, dashboard, etc.)")
                logger.info("5. Come back here and press ENTER to extract cookies")
                logger.info("=" * 70)
                input("\nPress ENTER when you're logged in and ready to extract cookies...")
            else:
                logger.warning("[WARNING] Manual mode doesn't work well in headless mode")
                logger.info("[INFO] Please use --no-login or login mode instead")
                return result
            
            # Navigate to target to ensure all cookies are set
            logger.info("Navigating to target page to ensure all cookies are set...")
            page.goto(TARGET_URL, wait_until='networkidle')
            time.sleep(2)
            
            # Extract cookies
            logger.info("Extracting cookies...")
            cookie_string = extract_cookies_from_page(page, domain="raincatcher.com")
            
            if cookie_string:
                result["success"] = True
                result["cookies"] = cookie_string
                
                try:
                    cookies = page.context.cookies()
                    result["cookie_list"] = [
                        {
                            "name": c.get('name'),
                            "value": c.get('value'),
                            "domain": c.get('domain'),
                        }
                        for c in cookies if 'raincatcher.com' in c.get('domain', '')
                    ]
                except:
                    pass
                
                logger.info("[OK] Cookies extracted successfully!")
                
    except Exception as e:
        logger.error(f"[ERROR] Failed: {e}")
        result["error"] = str(e)
    
    return result

def save_cookies(cookies: str, filename: str = "extracted_cookies.txt"):
    """Save cookies to a file"""
    try:
        with open(filename, 'w') as f:
            f.write(cookies)
        logger.info(f"[OK] Cookies saved to: {filename}")
        return True
    except Exception as e:
        logger.error(f"[ERROR] Failed to save cookies: {e}")
        return False

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Extract cookies from browser session",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract tracking cookies only (no login, no reCAPTCHA)
  python extract_cookies.py --no-login
  
  # Extract all cookies after login (requires passing reCAPTCHA)
  python extract_cookies.py
  
  # Extract cookies from existing logged-in browser (manual)
  # Open browser, login manually, then run:
  python extract_cookies.py --manual
        """
    )
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--no-login', action='store_true', help='Extract tracking cookies only (no login required, no reCAPTCHA)')
    parser.add_argument('--manual', action='store_true', help='Extract cookies from manually logged-in browser (keep browser open)')
    parser.add_argument('--save', action='store_true', help='Save cookies to file')
    parser.add_argument('--output', default='extracted_cookies.txt', help='Output filename')
    
    args = parser.parse_args()
    
    # Extract cookies based on method
    if args.no_login:
        logger.info("[METHOD] Extracting tracking cookies without login (NO reCAPTCHA needed)")
        result = extract_cookies_without_login(headless=args.headless)
    elif args.manual:
        logger.info("[METHOD] Manual extraction - you'll login manually, then we extract")
        logger.info("[INFO] Launching browser - login manually, then press Enter to extract cookies...")
        result = extract_cookies_manual(headless=args.headless)
    else:
        logger.info("[METHOD] Full login extraction (may require passing reCAPTCHA)")
        result = extract_cookies_from_browser(headless=args.headless)
    
    if result["success"]:
        print("\n" + "=" * 70)
        print("EXTRACTED COOKIES")
        print("=" * 70)
        print(result["cookies"])
        print("=" * 70)
        
        # Save if requested
        if args.save:
            save_cookies(result["cookies"], args.output)
        
        # Show cookie details
        if result.get("cookie_list"):
            print(f"\n[INFO] Total cookies: {len(result['cookie_list'])}")
            print("\nCookie Details:")
            for cookie in result["cookie_list"]:
                print(f"  • {cookie['name']}: {cookie['domain']}")
        
        print("\n[INFO] Copy the cookie string above and paste it into COOKIE_STRING in camoufox_working.py")
        
        if result.get("method") == "no_login":
            print("\n" + "=" * 70)
            print("IMPORTANT: You got tracking cookies only!")
            print("=" * 70)
            print("To get the WordPress auth cookie, you need to:")
            print("  1. Login manually in a browser")
            print("  2. Extract cookies from DevTools (Application → Cookies)")
            print("  3. OR use: python extract_cookies.py (full login mode)")
            print("  4. OR use: python extract_cookies.py --manual (you solve reCAPTCHA)")
            print("\nFor most cases, tracking cookies alone might be enough,")
            print("but for authenticated pages, you need the WordPress auth cookie.")
            print("=" * 70)
        
    else:
        print(f"\n[ERROR] Cookie extraction failed: {result.get('error', 'Unknown error')}")
        if 'traceback' in result:
            print("\nTraceback:")
            print(result['traceback'])
    
    return result

if __name__ == "__main__":
    main()

