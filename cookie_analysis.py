#!/usr/bin/env python3
"""
Cookie Analysis - Understand what's in your cookies
Shows what cookies contain and why auth cookies can't be generated
"""

import urllib.parse

def analyze_wordpress_cookie(cookie_value: str):
    """
    Analyze WordPress authentication cookie structure
    WordPress cookies have format: username|expiration|token|hash
    """
    print("=" * 70)
    print("WordPress Authentication Cookie Analysis")
    print("=" * 70)
    
    # URL decode the cookie value
    decoded = urllib.parse.unquote(cookie_value)
    parts = decoded.split('|')
    
    if len(parts) >= 4:
        username = parts[0]
        expiration = parts[1]
        token = parts[2]
        hash_value = parts[3]
        
        print(f"Username: {username}")
        print(f"Expiration (Unix timestamp): {expiration}")
        print(f"Token (session token): {token[:20]}...")
        print(f"Hash (HMAC signature): {hash_value[:20]}...")
        
        # Check expiration
        try:
            import time
            exp_time = int(expiration)
            current_time = int(time.time())
            is_expired = exp_time < current_time
            
            if is_expired:
                print(f"\n[WARNING] Cookie is EXPIRED (expired {current_time - exp_time} seconds ago)")
                print(f"   Expiration date: {time.ctime(exp_time)}")
            else:
                print(f"\n[OK] Cookie is VALID (expires in {exp_time - current_time} seconds)")
                print(f"   Expiration date: {time.ctime(exp_time)}")
        except:
            pass
        
        print("\n" + "=" * 70)
        print("Why This Cookie Can't Be Generated:")
        print("=" * 70)
        print("1. Token: Generated server-side during login")
        print("   - Cryptographically random")
        print("   - Stored in WordPress database")
        print("   - Unique to each login session")
        print()
        print("2. Hash: HMAC signature created with:")
        print("   - Server's SECRET KEY (not public)")
        print("   - Username + Expiration + Token")
        print("   - Prevents tampering/forgery")
        print()
        print("3. Expiration: Set by WordPress based on:")
        print("   - Login time")
        print("   - User settings")
        print("   - Security policies")
        print()
        print("4. Tracking cookies DON'T contain:")
        print("   - User credentials")
        print("   - Session tokens")
        print("   - Authentication data")
        print("   - Server secret keys")
        print()
        print("=" * 70)
        print("Conclusion: Cannot generate auth cookie from tracking cookies")
        print("The auth cookie requires server-side authentication.")
        print("=" * 70)
        
    else:
        print("Could not parse WordPress cookie format")

def analyze_tracking_cookies():
    """Show what tracking cookies contain"""
    print("\n" + "=" * 70)
    print("Tracking Cookies Analysis")
    print("=" * 70)
    print("Tracking cookies contain:")
    print()
    print("HubSpot (hubspotutk, __hstc, etc.):")
    print("  - Visitor tracking ID")
    print("  - Session ID")
    print("  - First visit timestamp")
    print("  - Last visit timestamp")
    print("  - Page view count")
    print("  [X] NO authentication data")
    print()
    print("Google Analytics (_ga, _gid):")
    print("  - Client ID (random number)")
    print("  - Session information")
    print("  - User properties")
    print("  [X] NO authentication data")
    print()
    print("Microsoft Clarity (_clck, _clsk):")
    print("  - Session ID")
    print("  - User interaction data")
    print("  [X] NO authentication data")
    print()
    print("=" * 70)
    print("None of these cookies can be used to:")
    print("  - Identify the logged-in user")
    print("  - Prove authentication")
    print("  - Generate a valid auth cookie")
    print("=" * 70)

def show_cookie_extraction_options():
    """Show practical options"""
    print("\n" + "=" * 70)
    print("Practical Options for Getting Auth Cookie")
    print("=" * 70)
    print()
    print("Option 1: Extract from Existing Session (BEST)")
    print("  - If you're logged in anywhere:")
    print("    -> Open DevTools -> Application -> Cookies")
    print("    -> Copy wordpress_logged_in_* cookie")
    print("    -> Works even if old (might just need refresh)")
    print()
    print("Option 2: Use Manual Login")
    print("  python extract_cookies.py --manual")
    print("  - You solve reCAPTCHA once")
    print("  - Extract cookie")
    print("  - Cookie lasts 14 days usually")
    print()
    print("Option 3: Use Tracking Cookies Only")
    print("  - Gets most cookies without login")
    print("  - May work for some pages (not protected ones)")
    print("  - Better than nothing for stealth")
    print()
    print("Option 4: Reuse Valid Cookie")
    print("  - If cookie is still valid (not expired)")
    print("  - Just use it again")
    print("  - Check expiration with this script")
    print()
    print("=" * 70)

if __name__ == "__main__":
    import sys
    
    # Example WordPress cookie from your string
    example_cookie = "matias-wainstein1%7C1767294861%7CFdZHbYzMoV6iz4uVerzEntRTX4pYN6qDCmjrjgwbezV%7C0e8d602eb81fffd9124980656c4a48df7e289c046764f0995597e2f41e1259be"
    
    print("\nAnalyzing your WordPress cookie...\n")
    analyze_wordpress_cookie(example_cookie)
    
    analyze_tracking_cookies()
    show_cookie_extraction_options()
    
    # Check if cookie is still valid
    print("\n" + "=" * 70)
    print("Checking Your Cookie Status...")
    print("=" * 70)
    
    import time
    decoded = urllib.parse.unquote(example_cookie)
    parts = decoded.split('|')
    if len(parts) >= 2:
        try:
            expiration = int(parts[1])
            current = int(time.time())
            if expiration > current:
                remaining_days = (expiration - current) / (24 * 60 * 60)
                print(f"[OK] Your cookie is STILL VALID!")
                print(f"  Expires in: {remaining_days:.1f} days")
                print(f"  You can reuse this cookie!")
            else:
                print(f"[WARNING] Your cookie has EXPIRED")
                print(f"  Expired: {time.ctime(expiration)}")
                print(f"  You'll need to extract a fresh one")
        except:
            pass

