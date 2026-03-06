#!/usr/bin/env python3
"""
Unity Free Assets Auto-Collector (Automated)
Automatically collects all free assets without manual interaction
Uses Selenium for browser automation
"""

import json
import time
import requests
from pathlib import Path
from typing import List, Dict
from datetime import datetime

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.edge.service import Service as EdgeService
    from selenium.webdriver.edge.options import Options as EdgeOptions
except ImportError:
    print("[ERROR] Selenium not installed. Run: pip install selenium")
    exit(1)

DATA_URL = "https://vanquish3r.github.io/greater-china-unity-assets/data.json"
PROGRESS_FILE = Path("./unity_assets/auto_progress.json")
OUTPUT_DIR = Path("./unity_assets")


class AutoAssetCollector:
    def __init__(self, email: str = None, password: str = None, headless: bool = False, debug: bool = False, use_brave: bool = False, use_edge: bool = False):
        self.email = email
        self.password = password
        self.headless = headless
        self.debug = debug
        self.use_brave = use_brave
        self.use_edge = use_edge
        self.output_dir = Path(OUTPUT_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.progress_file = PROGRESS_FILE
        self.assets: List[Dict] = []
        self.progress = self._load_progress()
        self.driver = None
        self.session_errors = []

    def _load_progress(self) -> Dict:
        """Load saved progress"""
        if self.progress_file.exists():
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {"collected": [], "total_free": 0, "failed": [], "skipped": []}
        return {"collected": [], "total_free": 0, "failed": [], "skipped": []}

    def _save_progress(self):
        """Save progress to file"""
        with open(self.progress_file, 'w', encoding='utf-8') as f:
            json.dump(self.progress, f, indent=2, ensure_ascii=False)

    def fetch_free_assets(self) -> bool:
        """Fetch only free assets"""
        print("[*] Fetching free assets from archive...")
        try:
            response = requests.get(DATA_URL, timeout=10)
            response.raise_for_status()
            all_assets = response.json()
            self.assets = [a for a in all_assets if a.get('IsFree', False)]
            self.progress["total_free"] = len(self.assets)
            self._save_progress()
            print(f"[OK] Found {len(self.assets)} free assets")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to fetch assets: {e}")
            return False

    def _init_driver(self, use_brave: bool = False, use_edge: bool = False):
        """Initialize Selenium WebDriver (Chrome, Brave, or Edge)"""
        print("[*] Initializing browser...")
        try:
            # Use Edge if requested
            if use_edge:
                print("[*] Initializing Microsoft Edge...")
                try:
                    from webdriver_manager.microsoft import EdgeChromiumDriverManager
                    edge_options = EdgeOptions()

                    if self.headless:
                        edge_options.add_argument("--headless")

                    edge_options.add_argument("--no-sandbox")
                    edge_options.add_argument("--disable-dev-shm-usage")
                    edge_options.add_argument("--disable-blink-features=AutomationControlled")
                    edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                    edge_options.add_experimental_option('useAutomationExtension', False)
                    edge_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

                    try:
                        service = EdgeService(EdgeChromiumDriverManager().install())
                    except Exception as e:
                        print(f"[WARN] Could not download EdgeDriver: {str(e)[:60]}")
                        print("[*] Trying to use system EdgeDriver...")
                        # Try without explicit driver download
                        service = None

                    try:
                        if service:
                            self.driver = webdriver.Edge(service=service, options=edge_options)
                        else:
                            self.driver = webdriver.Edge(options=edge_options)
                        print("[OK] Microsoft Edge initialized")
                        return True
                    except Exception as e:
                        print(f"[ERROR] Failed to launch Edge: {e}")
                        print("[*] Edge not available, trying Chrome...")
                        use_edge = False
                        use_brave = False
                        # Fall through to Chrome

                except Exception as e:
                    print(f"[ERROR] Edge initialization error: {e}")
                    print("[*] Falling back to Chrome...")
                    use_edge = False
                    use_brave = False

            # Use Chrome/Brave otherwise
            if not use_edge:
                from webdriver_manager.chrome import ChromeDriverManager
                chrome_options = Options()

                # Use Brave if requested
                if use_brave:
                    # Common Brave installation paths on Windows
                    brave_paths = [
                        "C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe",
                        "C:\\Program Files (x86)\\BraveSoftware\\Brave-Browser\\Application\\brave.exe",
                    ]
                    brave_found = False
                    for path in brave_paths:
                        if Path(path).exists():
                            chrome_options.binary_location = path
                            brave_found = True
                            print(f"[OK] Found Brave at: {path}")
                            break

                    if not brave_found:
                        print("[WARN] Brave not found, using Chrome instead")

                if self.headless:
                    chrome_options.add_argument("--headless")

                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                chrome_options.add_experimental_option('useAutomationExtension', False)
                chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

                try:
                    service = Service(ChromeDriverManager().install())
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                    print("[OK] Chrome/Brave initialized")
                    return True
                except Exception as e:
                    print(f"[ERROR] Failed to download ChromeDriver: {str(e)[:60]}")
                    print("[*] Trying system ChromeDriver...")
                    try:
                        self.driver = webdriver.Chrome(options=chrome_options)
                        print("[OK] Chrome/Brave initialized (using system driver)")
                        return True
                    except Exception as e2:
                        print(f"[ERROR] Failed to initialize Chrome: {e2}")
                        return False

        except Exception as e:
            print(f"[ERROR] Browser initialization failed: {e}")
            print("[TIP] Make sure you have internet connection to download WebDriver")
            print("[TIP] Or pre-download the appropriate WebDriver for your browser")
            return False

    def _login(self) -> bool:
        """Login to Unity account (skip if already logged in)"""
        print("[*] Checking login status...")
        try:
            # Try to go to asset store - if already logged in, it will work
            self.driver.get("https://assetstore.unity.com/")
            time.sleep(3)

            # Check if already logged in (look for my account or logout buttons)
            html = self.driver.page_source
            if "my-account" in html.lower() or "logout" in html.lower():
                print("[OK] Already logged in!")
                return True

            print("[!] Not logged in. Please login manually in the browser window.")
            print("[!] Open https://assetstore.unity.com/ in the browser and login")
            print("[!] Once logged in, return here and press ENTER")

            input("Press ENTER after you've logged in...")

            # Verify login by checking if we can access the account page
            self.driver.get("https://assetstore.unity.com/account/assets")
            time.sleep(2)

            if "my-account" in self.driver.page_source.lower() or "assets" in self.driver.current_url.lower():
                print("[OK] Login verified!")
                return True
            else:
                print("[WARN] Could not verify login, but continuing...")
                return True

        except Exception as e:
            print(f"[WARN] Login check error: {e}")
            print("[!] Proceeding anyway - make sure you're logged in!")
            return True

    def _collect_asset(self, asset: Dict) -> bool:
        """Collect a single asset to library"""
        try:
            url = asset['AssetURL']
            name = asset['Asset']

            print(f"    [*] Opening: {name}")
            self.driver.get(url)
            time.sleep(3)

            # Wait for page to load
            try:
                WebDriverWait(self.driver, 10).until(
                    lambda driver: driver.find_elements(By.TAG_NAME, "body")
                )
            except:
                pass

            # Debug: Save screenshot if requested
            if self.debug:
                screenshot_path = self.output_dir / f"debug_{len(self.progress['collected'])}.png"
                self.driver.save_screenshot(str(screenshot_path))
                print(f"    [DEBUG] Screenshot saved: {screenshot_path}")

            # First check if already owned (button shows "Open Asset" or "Download")
            try:
                # Check for multiple indicators of ownership
                already_owned_indicators = [
                    "//*[contains(text(), 'Open Asset')]",
                    "//*[contains(text(), 'View in My Assets')]",
                    "//button[contains(text(), 'Download')]",
                    "//a[contains(text(), 'Open Asset')]"
                ]

                for indicator in already_owned_indicators:
                    try:
                        self.driver.find_element(By.XPATH, indicator)
                        print(f"    [SKIP] Already in library: '{name}'")
                        self.progress["skipped"].append(url)
                        return True
                    except:
                        pass
            except:
                pass

            # Look for "Add to My Assets" button with multiple XPath attempts
            button_xpaths = [
                "//button[contains(text(), 'Add to My Assets')]",
                "//a[contains(text(), 'Add to My Assets')]",
                "//button[contains(., 'Add to My Assets')]",
                "//*[@data-testid='cta-button'][contains(text(), 'Add')]",
                "//button[contains(@class, 'add')]",
            ]

            collect_button = None
            found_xpath = None
            for xpath in button_xpaths:
                try:
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    if elements:
                        collect_button = elements[0]
                        found_xpath = xpath
                        break
                except:
                    pass

            if collect_button:
                try:
                    button_text = collect_button.text.strip()
                    button_html = collect_button.get_attribute("outerHTML")[:100]

                    if self.debug:
                        print(f"    [DEBUG] Button text: '{button_text}'")
                        print(f"    [DEBUG] Button HTML: {button_html}")
                        print(f"    [DEBUG] XPath matched: {found_xpath}")

                    self.driver.execute_script("arguments[0].scrollIntoView(true);", collect_button)
                    time.sleep(0.5)

                    # Try JavaScript click first (more reliable)
                    try:
                        self.driver.execute_script("arguments[0].click();", collect_button)
                        print(f"    [*] Clicked button via JavaScript")
                    except:
                        # Fallback to normal click
                        collect_button.click()
                        print(f"    [*] Clicked button via Selenium")

                    time.sleep(3)  # Wait for modal to appear

                    # Look for Terms of Service Accept button
                    # Uses '.' not 'text()' to match full content including nested spans
                    print(f"    [*] Looking for Terms of Service modal...")
                    accept_xpaths = [
                        "//button[normalize-space(.)='Accept']",
                        "//button[normalize-space(.)='I Accept']",
                        "//button[contains(., 'Accept') and not(contains(., 'Cancel'))]",
                        "//div[contains(@class,'modal')]//button[contains(.,'Accept')]",
                        "//div[contains(@role,'dialog')]//button[contains(.,'Accept')]",
                        "//*[contains(@class,'accept-btn')]",
                        "//*[contains(@data-testid,'accept')]",
                    ]
                    accept_clicked = False
                    for axpath in accept_xpaths:
                        try:
                            accept_button = WebDriverWait(self.driver, 4).until(
                                EC.element_to_be_clickable((By.XPATH, axpath))
                            )
                            btn_text = accept_button.text.strip()
                            print(f"    [*] Found Accept button: '{btn_text}' (via: {axpath[:60]})")
                            self.driver.execute_script("arguments[0].click();", accept_button)
                            print(f"    [*] Clicked Accept button, waiting 10 seconds...")
                            time.sleep(10)  # Wait for asset to be collected to library
                            accept_clicked = True
                            break
                        except:
                            pass
                    if not accept_clicked:
                        print(f"    [*] No Terms of Service modal found, waiting for confirmation...")
                        time.sleep(3)

                    print(f"    [OK] Clicked button for '{name}'")
                    self.progress["collected"].append(url)
                    return True

                except Exception as e:
                    print(f"    [FAIL] Click failed on '{name}': {str(e)[:40]}")
                    self.progress["failed"].append(url)
                    return False
            else:
                print(f"    [FAIL] No 'Add to My Assets' button found for '{name}'")
                self.progress["failed"].append(url)
                return False

        except Exception as e:
            print(f"    [ERROR] {str(e)[:50]}")
            self.progress["failed"].append(asset['AssetURL'])
            return False

    def run_automation(self):
        """Main automation loop"""
        if not self._init_driver(use_brave=self.use_brave, use_edge=self.use_edge):
            return False

        if not self._login():
            print("[WARN] Could not auto-login, continuing anyway...")

        remaining = [a for a in self.assets if a['AssetURL'] not in self.progress.get("collected", [])]
        total = len(self.assets)
        collected = len(self.progress.get("collected", []))

        print("\n" + "=" * 70)
        print(f"STARTING AUTOMATION")
        print("=" * 70)
        print(f"Progress: {collected}/{total}")
        print(f"Remaining: {len(remaining)}")
        print(f"Failed: {len(self.progress.get('failed', []))}")
        print("=" * 70 + "\n")

        try:
            for idx, asset in enumerate(remaining, 1):
                asset_num = collected + idx
                print(f"\n[{asset_num}/{total}] {asset['Asset']}")

                self._collect_asset(asset)

                self._save_progress()

                percent = (len(self.progress["collected"]) / total) * 100
                print(f"Progress: {len(self.progress['collected'])}/{total} ({percent:.1f}%)")

                # Be respectful with server - small delay between requests
                time.sleep(1)

        except KeyboardInterrupt:
            print("\n[WARN] Automation interrupted by user")
        except Exception as e:
            print(f"\n[ERROR] Automation error: {e}")
        finally:
            self._print_summary()
            if self.driver:
                self.driver.quit()

    def _print_summary(self):
        """Print summary statistics"""
        collected = len(self.progress.get("collected", []))
        failed = len(self.progress.get("failed", []))
        skipped = len(self.progress.get("skipped", []))
        total = self.progress.get("total_free", 0)

        print("\n" + "=" * 70)
        print("AUTOMATION SUMMARY")
        print("=" * 70)
        print(f"Successfully Collected: {collected}/{total}")
        print(f"Already Owned: {skipped}")
        print(f"Failed: {failed}")
        print("=" * 70)

        if failed > 0:
            print("\nFailed assets (will retry next run):")
            for url in self.progress["failed"][:10]:
                print(f"  - {url}")
            if len(self.progress["failed"]) > 10:
                print(f"  ... and {len(self.progress['failed']) - 10} more")

        if collected == total:
            print("\n[SUCCESS] All assets collected!")
        else:
            print(f"\n[INFO] Run again to continue: {total - collected} remaining")


def load_config(config_file="config.json"):
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"[WARN] Config file '{config_file}' not found. Using defaults and prompting for input.")
        return None
    except json.JSONDecodeError:
        print(f"[ERROR] Config file '{config_file}' is invalid JSON.")
        return None


def main():
    print("=" * 70)
    print("UNITY FREE ASSETS AUTOMATED COLLECTOR")
    print("=" * 70)
    print("\n[!] This automation requires:")
    print("    - One of: Microsoft Edge, Chrome, or Brave")
    print("    - To be logged in to Unity Asset Store")
    print("    - Some assets may require manual verification")
    print()

    try:
        from webdriver_manager.chrome import ChromeDriverManager
    except ImportError:
        print("[ERROR] webdriver-manager not installed")
        print("Run: pip install selenium webdriver-manager")
        return

    # Load configuration
    config = load_config("config.json")

    if config:
        print("[*] Loaded configuration from config.json")
        email = config.get("unity_email", "").strip() or None
        password = config.get("unity_password", "").strip() or None
        browser_name = config.get("browser", "edge").lower()
        headless = config.get("headless_mode", False)
        debug = config.get("debug_mode", False)
        auto_confirm = config.get("auto_confirm", False)

        # Map browser name to flags
        use_edge = browser_name in ["edge", "1"]
        use_brave = browser_name in ["brave", "2"]
        use_chrome = browser_name in ["chrome", "3"]

        if use_edge:
            print("[*] Using Microsoft Edge")
        elif use_brave:
            print("[*] Using Brave")
        else:
            print("[*] Using Chrome")

        if email:
            print(f"[*] Using email: {email}")
        else:
            print("[*] Using browser's existing login")

        if debug:
            print("[*] Debug mode: ON")
        if headless:
            print("[*] Headless mode: ON")
    else:
        # Prompt for input if no config
        print("\nBrowser Selection (recommended: Edge):")
        print("1. Microsoft Edge (RECOMMENDED - easiest)")
        print("2. Brave")
        print("3. Chrome")
        browser_choice = input("\nChoose browser (1-3, default: 1): ").strip() or "1"

        use_edge = browser_choice == "1"
        use_brave = browser_choice == "2"

        if use_edge:
            print("[*] Using Microsoft Edge")
        elif use_brave:
            print("[*] Using Brave")
        else:
            print("[*] Using Chrome")

        # Get credentials (optional, for auto-login)
        email = input("\nEnter your Unity email (leave blank to use browser's existing login): ").strip()
        password = None

        if email:
            import getpass
            password = getpass.getpass("Enter your password (or press ENTER to skip auto-login): ")
            if not password:
                email = None
                print("[*] Will use existing browser login instead")
        else:
            print("[*] Will use existing browser login")

        headless = input("\nRun in headless mode? (y/n, default: n): ").lower() == 'y'
        debug = input("Enable debug mode? (y/n, default: n): ").lower() == 'y'
        auto_confirm = False

    # Create and run collector
    collector = AutoAssetCollector(email=email, password=password, headless=headless, debug=debug, use_brave=use_brave, use_edge=use_edge)

    if not collector.fetch_free_assets():
        return

    print(f"\nReady to collect {len(collector.assets)} free assets")

    if auto_confirm:
        print("[*] Auto-confirm enabled, starting automation...")
        confirm = 'y'
    else:
        confirm = input("Start automation? (y/n): ").lower()

    if confirm == 'y':
        collector.run_automation()
    else:
        print("Cancelled")


if __name__ == "__main__":
    main()
