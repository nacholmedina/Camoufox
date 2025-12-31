#!/usr/bin/env python3
"""
Automated Cookie Generator - Fully automated cookie extraction
Uses HubSpot API endpoints and automated login to generate all cookies
"""

import time
import json
import requests
from typing import Dict, List, Optional
from camoufox.sync_api import Camoufox
import logging
import random

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
TARGET_URL = "https://raincatcher.com/listings/"
LOGIN_URL = "https://raincatcher.com/login/"
USERNAME = "m.wainstein@thesiscapital.com"
PASSWORD = "Thesis2024!"

SELECTORS = {
    "username": "#username-689",
    "password": "#user_password-689",
    "submit": "#um-submit-btn"
}

class AutomatedCookieGenerator:
    """Fully automated cookie generation system"""
    
    def __init__(self):
        self.session = requests.Session()
        self.cookies = {}
        self.hubspot_utk = None
        
    def generate_tracking_cookies(self, use_browser: bool = True) -> Dict:
        """
        Generate all tracking cookies by visiting pages (like browser does)
        Based on the curl requests you showed - these cookies are set just by visiting
        Uses browser (Camoufox) to execute JavaScript and get all cookies
        """
        logger.info("=" * 70)
        logger.info("AUTOMATED TRACKING COOKIE GENERATION")
        logger.info("=" * 70)
        
        if use_browser:
            return self._generate_with_browser()
        else:
            return self._generate_with_requests()
    
    def _generate_with_browser(self) -> Dict:
        """Generate cookies using browser (executes JavaScript)"""
        logger.info("Using browser to execute JavaScript and generate cookies...")
        
        try:
            config = {
                'headless': True,
                'humanize': True,
                'block_webrtc': True,
            }
            
            with Camoufox(**config) as browser:
                page = browser.new_page()
                
                # Step 1: Visit homepage
                logger.info("Step 1: Visiting homepage...")
                page.goto("https://raincatcher.com/", wait_until='networkidle')
                time.sleep(3)  # Wait for tracking scripts
                
                # Step 2: Visit login page (triggers all cookies from your curl example)
                logger.info("Step 2: Visiting login page...")
                page.goto("https://raincatcher.com/login/?redirect_to=https%3A%2F%2Fraincatcher.com%2Fbusiness-listings%2F", 
                         wait_until='networkidle')
                time.sleep(3)
                
                # Step 3: Hover/click simulation (like your curl prefetch)
                logger.info("Step 3: Simulating interaction...")
                try:
                    # Try to hover over login link or trigger prefetch
                    page.evaluate("""
                        // Trigger any hover events or prefetch
                        document.dispatchEvent(new Event('mousemove'));
                    """)
                    time.sleep(2)
                except:
                    pass
                
                # Extract all cookies - get ALL cookies first
                all_cookies = page.context.cookies()
                logger.info(f"[DEBUG] Found {len(all_cookies)} total cookies in context")
                
                cookie_dict = {}
                
                # Get all cookies regardless of domain first
                for cookie in all_cookies:
                    name = cookie.get('name', '')
                    value = cookie.get('value', '')
                    domain = cookie.get('domain', '')
                    
                    # Log all cookies for debugging
                    logger.debug(f"Cookie: {name} (domain: {domain})")
                    
                    # Accept cookies for raincatcher.com, .raincatcher.com, or any related domain
                    if 'raincatcher.com' in domain.lower() or domain == '' or not domain:
                        cookie_dict[name] = value
                
                # Also try JavaScript method to get cookies (this gets document.cookie)
                try:
                    js_cookies = page.evaluate("() => document.cookie")
                    logger.info(f"[DEBUG] JavaScript cookies: {len(js_cookies)} chars")
                    if js_cookies:
                        # Parse JS cookies and add to dict
                        for cookie_pair in js_cookies.split('; '):
                            if '=' in cookie_pair and cookie_pair.strip():
                                name, value = cookie_pair.split('=', 1)
                                cookie_dict[name.strip()] = value.strip()
                                logger.debug(f"JS Cookie: {name.strip()}")
                except Exception as e:
                    logger.debug(f"[DEBUG] JS cookie extraction failed: {e}")
                
                # Try navigating to listings page to trigger more cookies
                try:
                    logger.info("Step 4: Visiting listings page to trigger additional cookies...")
                    page.goto("https://raincatcher.com/listings/", wait_until='networkidle')
                    time.sleep(3)
                    
                    # Get cookies again
                    more_cookies = page.context.cookies()
                    for cookie in more_cookies:
                        name = cookie.get('name', '')
                        value = cookie.get('value', '')
                        if name and name not in cookie_dict:
                            cookie_dict[name] = value
                except:
                    pass
                
                logger.info(f"[OK] Generated {len(cookie_dict)} tracking cookies via browser")
                logger.info(f"Cookie names: {', '.join(list(cookie_dict.keys())[:15])}")
                
                return cookie_dict
                
        except Exception as e:
            logger.error(f"[ERROR] Browser-based generation failed: {e}")
            logger.info("Falling back to requests method...")
            return self._generate_with_requests()
    
    def _generate_with_requests(self) -> Dict:
        """Generate cookies using requests library (limited - no JavaScript)"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'es-US,es-ES;q=0.9,es-419;q=0.8,es;q=0.7,en;q=0.6',
            'Sec-Ch-Ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
        }
        
        # Step 1: Visit homepage to get initial cookies
        logger.info("Step 1: Visiting homepage...")
        try:
            response = self.session.get("https://raincatcher.com/", headers=headers, timeout=15)
            logger.info(f"[OK] Homepage visited: {response.status_code}")
            
            # Extract hubspotutk
            for cookie in self.session.cookies:
                if 'hubspotutk' in cookie.name.lower():
                    self.hubspot_utk = cookie.value
                    logger.info(f"[OK] Found HubSpot UTK: {self.hubspot_utk[:20]}...")
                    break
        except Exception as e:
            logger.warning(f"[WARNING] Homepage visit failed: {e}")
        
        # Step 2: Visit login page (this triggers more cookies - from your curl example)
        logger.info("Step 2: Visiting login page to trigger all cookies...")
        try:
            login_headers = headers.copy()
            login_headers.update({
                'Referer': 'https://raincatcher.com/',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'same-origin',
            })
            
            # Build cookie header from existing cookies
            cookie_header = "; ".join([f"{c.name}={c.value}" for c in self.session.cookies])
            if cookie_header:
                login_headers['Cookie'] = cookie_header
            
            response = self.session.get(
                "https://raincatcher.com/login/?redirect_to=https%3A%2F%2Fraincatcher.com%2Fbusiness-listings%2F",
                headers=login_headers,
                timeout=15
            )
            logger.info(f"[OK] Login page visited: {response.status_code}")
        except Exception as e:
            logger.warning(f"[WARNING] Login page visit failed: {e}")
        
        # Step 3: Prefetch login page (like browser does on hover - from your curl example)
        logger.info("Step 3: Simulating prefetch (hover behavior)...")
        try:
            prefetch_headers = headers.copy()
            prefetch_headers.update({
                'Referer': 'https://raincatcher.com/login/?redirect_to=https%3A%2F%2Fraincatcher.com%2Fbusiness-listings%2F',
                'Sec-Fetch-Dest': 'empty',
                'Sec-Fetch-Mode': 'no-cors',
                'Sec-Fetch-Site': 'same-origin',
                'Sec-Purpose': 'prefetch',
                'Priority': 'u=4, i',
            })
            
            cookie_header = "; ".join([f"{c.name}={c.value}" for c in self.session.cookies])
            if cookie_header:
                prefetch_headers['Cookie'] = cookie_header
            
            response = self.session.get("https://raincatcher.com/login/", headers=prefetch_headers, timeout=15)
            logger.info(f"[OK] Prefetch completed: {response.status_code}")
        except Exception as e:
            logger.warning(f"[WARNING] Prefetch failed: {e}")
        
        # Step 4: Call HubSpot APIs to trigger additional cookies
        logger.info("Step 4: Calling HubSpot APIs...")
        try:
            if self.hubspot_utk:
                # HubSpot Forms API
                hubspot_forms_url = f"https://forms-na2.hscollectedforms.net/collected-forms/v1/config/json?portalId=49125586&utk={self.hubspot_utk}"
                response = self.session.get(hubspot_forms_url,
                    headers={
                        'accept': 'application/json, text/plain, */*',
                        'accept-language': 'es-US,es-ES;q=0.9,es-419;q=0.8,es;q=0.7,en;q=0.6',
                        'origin': 'https://raincatcher.com',
                        'referer': 'https://raincatcher.com/',
                        'sec-fetch-dest': 'empty',
                        'sec-fetch-mode': 'cors',
                        'sec-fetch-site': 'cross-site',
                    },
                    timeout=10
                )
                logger.info(f"[OK] HubSpot Forms API: {response.status_code}")
        except Exception as e:
            logger.warning(f"[WARNING] HubSpot Forms API failed: {e}")
        
        try:
            # HubSpot Script Loader API
            hubspot_script_url = "https://api-na2.hubapi.com/hs-script-loader-public/v2/config/pixels-and-events/json?portalId=49125586"
            cookie_header = "; ".join([f"{c.name}={c.value}" for c in self.session.cookies])
            headers = {
                'accept': '*/*',
                'accept-language': 'es-US,es-ES;q=0.9,es-419;q=0.8,es;q=0.7,en;q=0.6',
                'origin': 'https://raincatcher.com',
                'referer': 'https://raincatcher.com/',
                'sec-fetch-dest': 'empty',
                'sec-fetch-mode': 'cors',
                'sec-fetch-site': 'cross-site',
            }
            if cookie_header:
                headers['Cookie'] = cookie_header
            
            response = self.session.get(hubspot_script_url, headers=headers, timeout=10)
            logger.info(f"[OK] HubSpot Script Loader API: {response.status_code}")
        except Exception as e:
            logger.warning(f"[WARNING] HubSpot Script Loader API failed: {e}")
        
        # Extract all cookies
        cookie_dict = {}
        for cookie in self.session.cookies:
            cookie_dict[cookie.name] = cookie.value
        
        logger.info(f"\n[OK] Generated {len(cookie_dict)} tracking cookies via requests")
        logger.info(f"Cookie names: {', '.join(list(cookie_dict.keys())[:10])}")
        logger.warning("[WARNING] Requests method may miss JavaScript-set cookies")
        logger.warning("[WARNING] Use browser method for complete cookie set")
        return cookie_dict
    
    def generate_all_cookies(self) -> str:
        """
        Generate tracking cookies automatically (NO WordPress cookie - login fails due to reCAPTCHA)
        Returns cookie string in format: name=value; name2=value2
        """
        logger.info("=" * 70)
        logger.info("FULLY AUTOMATED TRACKING COOKIE GENERATION")
        logger.info("=" * 70)
        logger.info("Note: WordPress auth cookie NOT generated (login fails due to reCAPTCHA)")
        logger.info("      Add WordPress cookie manually if needed from existing session")
        logger.info("-" * 70)
        
        # Generate tracking cookies (always works)
        logger.info("\nGenerating tracking cookies using browser...")
        self.cookies = self.generate_tracking_cookies(use_browser=True)
        
        # Build cookie string (tracking cookies only)
        cookie_pairs = []
        for name, value in self.cookies.items():
            cookie_pairs.append(f"{name}={value}")
        
        cookie_string = "; ".join(cookie_pairs)
        
        logger.info("\n" + "=" * 70)
        logger.info("COOKIE GENERATION SUMMARY")
        logger.info("=" * 70)
        logger.info(f"Tracking cookies generated: {len(self.cookies)}")
        logger.info(f"WordPress auth cookie: NOT INCLUDED (login blocked by reCAPTCHA)")
        logger.info(f"Total cookies: {len(cookie_pairs)}")
        logger.info("=" * 70)
        logger.info("To add WordPress cookie:")
        logger.info("  1. Extract from existing logged-in browser session")
        logger.info("  2. Add manually to cookie string")
        logger.info("=" * 70)
        
        return cookie_string

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Automated tracking cookie generator (WordPress cookie requires manual extraction)",
        epilog="""
This script ONLY generates tracking cookies automatically.
WordPress auth cookie cannot be automated (login blocked by reCAPTCHA).

To get WordPress cookie:
  - Extract from existing logged-in browser session
  - Use DevTools -> Application -> Cookies
  - Then manually add to the cookie string
        """
    )
    parser.add_argument('--save', action='store_true', 
                       help='Save cookies to file')
    parser.add_argument('--output', default='auto_generated_cookies.txt',
                       help='Output filename')
    
    args = parser.parse_args()
    
    generator = AutomatedCookieGenerator()
    cookie_string = generator.generate_all_cookies()
    
    print("\n" + "=" * 70)
    print("GENERATED COOKIE STRING")
    print("=" * 70)
    print(cookie_string)
    print("=" * 70)
    
    if args.save:
        try:
            with open(args.output, 'w') as f:
                f.write(cookie_string)
            print(f"\n[OK] Cookies saved to: {args.output}")
        except Exception as e:
            print(f"\n[ERROR] Failed to save: {e}")
    
    print("\n[INFO] Copy the cookie string above into COOKIE_STRING in camoufox_working.py")
    print("\n" + "=" * 70)
    print("IMPORTANT: WordPress cookie NOT included")
    print("=" * 70)
    print("This script ONLY generates tracking cookies automatically.")
    print("WordPress auth cookie MUST be added manually:")
    print("  1. Login in a browser (solve reCAPTCHA manually)")
    print("  2. Extract cookie from DevTools -> Application -> Cookies")
    print("  3. Add it to the cookie string above")
    print("\nFormat: existing_cookies; wordpress_logged_in_*=cookie_value")
    print("=" * 70)
    
    return cookie_string

if __name__ == "__main__":
    main()

