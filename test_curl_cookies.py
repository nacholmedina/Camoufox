#!/usr/bin/env python3
"""
Test if cookies from curl commands work for login/access
"""

import requests
from camoufox.sync_api import Camoufox
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Cookies from your curl (decoded)
COOKIES_FROM_CURL = """_gcl_au=1.1.978309630.1767126927; _gid=GA1.2.926133086.1767126927; _gat=1; _clck=1ww75rm%5E2%5Eg2a%5E0%5E2190; __hstc=15157673.f7f2ca5932cfd48c2256729e95c9838d.1766415135835.1767126475602.1767126928635.8; hubspotutk=f7f2ca5932cfd48c2256729e95c9838d; __hssrc=1; _ga_3JDEY9639Y=GS2.1.s1767126926$o1$g1$t1767126938$j48$l0$h382030603; _ga=GA1.1.1879660323.1767126927; _clsk=10aiuwe%5E1767126938427%5E4%5E1%5Ez.clarity.ms%2Fcollect; __hssc=15157673.2.1767126928635"""

def test_with_requests():
    """Test accessing login/listings with these cookies"""
    logger.info("Testing cookies with requests library...")
    
    session = requests.Session()
    
    # Parse cookies
    for cookie_pair in COOKIES_FROM_CURL.split('; '):
        if '=' in cookie_pair:
            name, value = cookie_pair.split('=', 1)
            session.cookies.set(name.strip(), value.strip(), domain='raincatcher.com')
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'es-US,es-ES;q=0.9,es-419;q=0.8,es;q=0.7,en;q=0.6',
    }
    
    # Test accessing login page
    logger.info("Testing login page access...")
    try:
        response = session.get("https://raincatcher.com/login/", headers=headers, timeout=10)
        logger.info(f"Login page: {response.status_code}")
        if response.status_code == 200:
            logger.info("[OK] Can access login page with these cookies")
    except Exception as e:
        logger.error(f"Failed: {e}")
    
    # Test accessing listings (should fail without auth)
    logger.info("Testing listings access (should require auth)...")
    try:
        response = session.get("https://raincatcher.com/business-listings/", headers=headers, timeout=10)
        logger.info(f"Listings page: {response.status_code}")
        if response.status_code == 200:
            if "login" in response.url.lower() or "login" in response.text.lower()[:1000]:
                logger.warning("[RESULT] Redirected to login - cookies don't provide auth")
            else:
                logger.info("[OK] Can access listings!")
        else:
            logger.info(f"[INFO] Status {response.status_code} - check if redirected")
    except Exception as e:
        logger.error(f"Failed: {e}")

def test_with_camoufox():
    """Test with Camoufox using these cookies"""
    logger.info("\nTesting with Camoufox browser...")
    
    # Parse cookies for Camoufox format
    cookies_list = []
    for cookie_pair in COOKIES_FROM_CURL.split('; '):
        if '=' in cookie_pair:
            name, value = cookie_pair.split('=', 1)
            cookies_list.append({
                'name': name.strip(),
                'value': value.strip(),
                'domain': 'raincatcher.com',
                'path': '/'
            })
    
    try:
        config = {
            'headless': True,
            'humanize': True,
            'block_webrtc': True,
        }
        
        with Camoufox(**config) as browser:
            page = browser.new_page()
            
            # Set cookies
            logger.info(f"Setting {len(cookies_list)} cookies...")
            page.context.add_cookies(cookies_list)
            
            # Try to access listings
            logger.info("Accessing listings page...")
            page.goto("https://raincatcher.com/business-listings/", wait_until='networkidle')
            time.sleep(3)
            
            current_url = page.url
            page_title = page.title()
            
            logger.info(f"Current URL: {current_url}")
            logger.info(f"Page title: {page_title}")
            
            if "login" in current_url.lower():
                logger.warning("[RESULT] Redirected to login - these cookies don't provide authentication")
                logger.info("Cookies work for tracking but NOT for authenticated access")
            else:
                logger.info("[OK] Successfully accessed listings!")
                
    except Exception as e:
        logger.error(f"Failed: {e}")

if __name__ == "__main__":
    print("=" * 70)
    print("TESTING COOKIES FROM CURL COMMANDS")
    print("=" * 70)
    test_with_requests()
    test_with_camoufox()
    print("\n" + "=" * 70)
    print("CONCLUSION: These are TRACKING cookies only.")
    print("They work for visiting pages but DON'T provide authentication.")
    print("You still need WordPress auth cookie for login/authenticated access.")
    print("=" * 70)

