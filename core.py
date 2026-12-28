def notify_discord(user_id, username, password, cookie, email=None):
    webhook = os.getenv("DISCORD_WEBHOOK", "").strip()
    if not webhook:
        return
    if email:
        line = f"{user_id}:{username}:{email}:{password}:{cookie}"
    else:
        line = f"{user_id}:{username}:{password}:{cookie}"
    try:
        import requests as plain_requests
        plain_requests.post(webhook, json={"content": f"`{line}`"}, timeout=8)
    except Exception:
        pass

def check_target_reached():
    target = int(os.getenv("TARGET_ACCOUNTS", "0") or "0")
    if target <= 0:
        return
    if generated_count >= target:
        global thread_restart_enabled
        if thread_restart_enabled:
            thread_restart_enabled = False
            tprint(f"Target of {target} accounts reached. Stopping workers...")
            threading.Thread(target=lambda: wait_for_threads_and_exit(f"Target of {target} accounts reached.")).start()
