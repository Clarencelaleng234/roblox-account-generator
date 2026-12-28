# language: Python, file: main.py, target: Render / headless
import threading, os, json
from core import thread_worker, set_runtime_options
from utils import *
from tempmail import get_tempmail_public_apiKey

def inject_secrets():
    key = os.getenv("ROSOLVE_KEY", "").strip()
    if key:
        with open("config.json", "r") as f:
            cfg = json.load(f)
        cfg["captcha_settings"]["api_keys"]["rosolve"] = key
        with open("config.json", "w") as f:
            json.dump(cfg, f, indent=4)

    proxies_raw = os.getenv("PROXIES", "").strip()
    if proxies_raw:
        os.makedirs("input", exist_ok=True)
        with open("input/proxies.txt", "w") as f:
            for line in proxies_raw.split(","):
                line = line.strip()
                if line:
                    f.write(line + "\n")

def main():
    global thread_restart_enabled
    inject_secrets()

    set_console_title("Roblox Account Generator (headless)")

    proxy_list = load_proxies("input/proxies.txt")
    if not proxy_list:
        fprint("Failed to load any proxies. Set PROXIES env or fill input/proxies.txt")
        safe_exit()
        return

    config = load_config()
    acc_settings = config.get("account_settings", {})
    ev_raw = acc_settings.get("email_verification", False)
    if isinstance(ev_raw, dict):
        email_verification = ev_raw.get("enabled", False)
    else:
        email_verification = bool(ev_raw)

    dn_cfg = acc_settings.get("display_name", {})
    dn_enabled = dn_cfg.get("enabled", False) if isinstance(dn_cfg, dict) else False
    dn_mode = dn_cfg.get("mode", "custom") if isinstance(dn_cfg, dict) else "custom"
    dn_custom_name = dn_cfg.get("custom_name", "") if isinstance(dn_cfg, dict) else ""

    cp_cfg = acc_settings.get("custom_password", {})
    cp_enabled = cp_cfg.get("enabled", False) if isinstance(cp_cfg, dict) else False
    cp_password = cp_cfg.get("password", "") if isinstance(cp_cfg, dict) else ""

    safe_print(f"{f.LIGHTBLUE_EX}Settings:")
    if cp_enabled:
        safe_print(f"{f.LIGHTBLUE_EX} Custom password: enabled ({cp_password})")
    else:
        safe_print(f"{f.LIGHTBLUE_EX} Custom password: disabled")

    if email_verification:
        safe_print(f"{f.LIGHTBLUE_EX} Email verification: enabled")
    else:
        safe_print(f"{f.LIGHTBLUE_EX} Email verification: disabled")

    if dn_enabled:
        safe_print(f"{f.LIGHTBLUE_EX} Custom display name: enabled ({dn_mode})")
    else:
        safe_print(f"{f.LIGHTBLUE_EX} Custom display name: disabled")

    if email_verification:
        safe_print(f"{f.LIGHTBLUE_EX}Fetching tempmail API key..")
        api_key, error = get_tempmail_public_apiKey()
        if not api_key:
            safe_print(f" Failed to fetch tempmail API key: {error}")
            safe_exit()
            return
        safe_print(f" Successfully fetched tempmail API key.")

    set_runtime_options(email_verification, dn_cfg if isinstance(dn_cfg, dict) else {})
    set_runtime_custom_password(cp_cfg if isinstance(cp_cfg, dict) else {})

    target_thread_count = int(os.getenv("THREAD_COUNT", "5"))
    target_accounts = int(os.getenv("TARGET_ACCOUNTS", "80"))
    os.environ["TARGET_ACCOUNTS"] = str(target_accounts)

    os.system('cls' if os.name == 'nt' else 'clear')
    set_start_time()

    safe_print(f"{f.LIGHTGREEN_EX}Tool started (threads={target_thread_count}, target={target_accounts})")

    for i in range(target_thread_count):
        start_worker_thread(i + 1, thread_worker)

    monitor_thread = threading.Thread(target=thread_monitor, args=(thread_worker,), daemon=True)
    monitor_thread.start()

    try:
        monitor_thread.join()
    except KeyboardInterrupt:
        thread_restart_enabled = False
        safe_exit()

if __name__ == "__main__":
    main()
