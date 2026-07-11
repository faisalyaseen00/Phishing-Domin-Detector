import time


def run_worker_loop():
    print("[WORKER] Started (placeholder loop). Press Ctrl+C to exit.")
    try:
        while True:
            # TODO: poll scan_queue table or in-memory queue
            time.sleep(2)
    except KeyboardInterrupt:
        print("[WORKER] Stopped.")


if __name__ == "__main__":
    run_worker_loop()


