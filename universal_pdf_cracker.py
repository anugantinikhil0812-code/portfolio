import io
import itertools
import os
import string
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import pikepdf

# --- CONFIGURATION ---
PDF_PATH = "statement.pdf"
WORDLIST_PATH = "wordlist.txt"  # Optional: path to a wordlist (e.g., rockyou.txt)

# Cap CPU usage so your PC doesn't freeze (e.g., 2 cores)
MAX_CPU_CORES = max(1, min(2, os.cpu_count() or 1))

# Full printable ASCII set for brute-force stage
FULL_CHARSET = string.ascii_letters + string.digits + string.punctuation + " "
BRUTE_MIN_LEN = 1
BRUTE_MAX_LEN = 5  # Increase cautiously; 95^L grows exponentially


def load_pdf_bytes(pdf_path):
    """Load PDF into RAM once so workers don't repeatedly read from disk."""
    with open(pdf_path, "rb") as f:
        return f.read()


def try_password(pdf_bytes, password):
    try:
        with pikepdf.open(io.BytesIO(pdf_bytes), password=password):
            return True
    except pikepdf.PasswordError:
        return False


def stage_wordlist(pdf_bytes, wordlist_path):
    """Stage 1: Fast dictionary attack."""
    if not wordlist_path or not os.path.exists(wordlist_path):
        return None
    print(f"[Stage 1] Running wordlist attack using '{wordlist_path}'...")
    with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            pwd = line.strip()
            if pwd and try_password(pdf_bytes, pwd):
                return pwd
    return None


def _brute_worker(pdf_bytes, prefix_tuple, remaining_len, charset):
    prefix = "".join(prefix_tuple)
    for combo in itertools.product(charset, repeat=remaining_len):
        pwd = prefix + "".join(combo)
        if try_password(pdf_bytes, pwd):
            return pwd
    return None


def stage_bruteforce(pdf_bytes, min_len, max_len, charset):
    """Stage 2: Multi-core full-character brute-force with CPU cap."""
    print(f"[Stage 2] Brute-forcing lengths {min_len}–{max_len} using {MAX_CPU_CORES} CPU core(s)...")
    for length in range(min_len, max_len + 1):
        print(f"  -> Testing length {length} ({len(charset)**length:,} combinations)...")
        if length <= 2:
            for combo in itertools.product(charset, repeat=length):
                pwd = "".join(combo)
                if try_password(pdf_bytes, pwd):
                    return pwd
        else:
            prefix_len = 2
            remaining = length - prefix_len
            prefixes = list(itertools.product(charset, repeat=prefix_len))
            with ProcessPoolExecutor(max_workers=MAX_CPU_CORES) as executor:
                futures = [
                    executor.submit(_brute_worker, pdf_bytes, p, remaining, charset)
                    for p in prefixes
                ]
                for future in as_completed(futures):
                    found = future.result()
                    if found:
                        executor.shutdown(wait=False, cancel_futures=True)
                        return found
    return None


def crack_any_pdf(pdf_path):
    pdf_bytes = load_pdf_bytes(pdf_path)

    # Check if already unlocked
    if try_password(pdf_bytes, ""):
        print("[INFO] PDF is not password-protected.")
        return ""

    start = time.time()

    # 1. Wordlist stage
    found = stage_wordlist(pdf_bytes, WORDLIST_PATH)
    if found:
        print(f"\n[SUCCESS] Password found in {time.time() - start:.2f}s: '{found}'")
        return found

    # 2. Full character brute-force stage
    found = stage_bruteforce(pdf_bytes, BRUTE_MIN_LEN, BRUTE_MAX_LEN, FULL_CHARSET)
    if found:
        print(f"\n[SUCCESS] Password found in {time.time() - start:.2f}s: '{found}'")
        return found

    print(f"\n[FAILED] Password not found after {time.time() - start:.2f}s.")
    return None


if __name__ == "__main__":
    crack_any_pdf(PDF_PATH)