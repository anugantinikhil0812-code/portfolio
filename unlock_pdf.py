from pypdf import PdfReader

# Replace with the exact path/filename of your downloaded PDF
PDF_PATH = "statement.pdf"

# All possible 4-character name prefixes from your passbook and PAN/Aadhaar
PREFIXES = [
    "GULL", "SWAM", "CHEL", "GOUD",
    "MR G", "MRGU", "MR. ", "MR.G",
    "CH S", "CHSW", "CH. ", "G. S",
    "gull", "swam", "chel", "goud"  # lowercase fallback
]

# Standalone numeric/ID passwords to test first
STATIC_PASSWORDS = [
    "2018647768",
    "02018647768",
    "520101217103126",
    "10011983",
    "01011983",
    "10011980",
]

def generate_candidates():
    # 1. Test static IDs and full DOBs first
    for pwd in STATIC_PASSWORDS:
        yield pwd

    # 2. Generate all 366 valid DDMM combinations for every prefix
    days_in_month = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    for prefix in PREFIXES:
        for month in range(1, 13):
            for day in range(1, days_in_month[month - 1] + 1):
                ddmm = f"{day:02d}{month:02d}"
                yield f"{prefix}{ddmm}"

def crack_pdf(pdf_path):
    reader = PdfReader(pdf_path)

    if not reader.is_encrypted:
        print("This PDF is not password-protected.")
        return

    print(f"Testing passwords on '{pdf_path}'...")
    attempts = 0

    for password in generate_candidates():
        attempts += 1
        # reader.decrypt() returns 1 (user password) or 2 (owner password) on success
        if reader.decrypt(password) > 0:
            print(f"\n[SUCCESS] Password found after {attempts} attempts: '{password}'")
            return password

    print(f"\n[FAILED] Password not found after {attempts} attempts.")
    return None

if __name__ == "__main__":
    crack_pdf(PDF_PATH)