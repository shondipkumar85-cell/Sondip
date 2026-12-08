# -*- coding: utf-8 -*-
"""
Brand Update Script: Pranto -> Sondip
"""
import os
import re
import shutil
from datetime import datetime

# ==================== কনফিগারেশন ====================
TARGET_DIR = "."  # প্রজেক্ট ফোল্ডারের পাথ (যেমন: "Pranto-main" অথবা ".")
OLD_NAME = "Pranto"
NEW_NAME = "Sondip"

# টেলিগ্রাম হ্যান্ডেল (@Gaming_With_Pranto) আপডেট করতে চাইলে True, না চাইলে False দিন
UPDATE_TELEGRAM_HANDLE = True

# ব্যাকআপ নিতে চাইলে True রাখুন
CREATE_BACKUP = True

# যে ফাইল এক্সটেনশনগুলো স্ক্যান করা হবে
ALLOWED_EXTENSIONS = {".py", ".html", ".css", ".js", ".json", ".txt", ".md", ".toml"}

# যে ফোল্ডারগুলো বাদ যাবে
IGNORE_DIRS = {"__pycache__", ".git", "assets", "venv", ".venv", "backup_brand"}
# =====================================================


def replace_brand_case_preserving(text: str, old: str, new: str) -> tuple[str, int]:
    """কেস (Title/UPPER/lower) ঠিক রেখে ব্র্যান্ড নাম পরিবর্তন করে।"""
    count = 0

    def _repl(match):
        nonlocal count
        word = match.group(0)
        count += 1
        if word.isupper():
            return new.upper()
        if word.islower():
            return new.lower()
        if word[0].isupper():
            return new.capitalize()
        return new

    pattern = re.compile(re.escape(old), re.IGNORECASE)
    updated_text = pattern.sub(_repl, text)
    return updated_text, count


def main():
    base_dir = os.path.abspath(TARGET_DIR)
    self_path = os.path.abspath(__file__)

    if not os.path.isdir(base_dir):
        print(f"[ERROR] ফোল্ডার পাওয়া যায়নি: {base_dir}")
        return

    backup_root = None
    if CREATE_BACKUP:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_root = os.path.join(base_dir, f"backup_brand_{ts}")

    total_files_updated = 0
    total_replacements = 0

    print("=" * 55)
    print(f"  Brand Updater: {OLD_NAME}  --->  {NEW_NAME}")
    print(f"  Target Dir   : {base_dir}")
    print("=" * 55)

    for root, dirs, files in os.walk(base_dir):
        # অপ্রয়োজনীয় ফোল্ডার বাদ দেওয়া
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith("backup_brand_")]

        for fname in files:
            fpath = os.path.join(root, fname)
            if os.path.abspath(fpath) == self_path:
                continue

            _, ext = os.path.splitext(fname)
            if ext.lower() not in ALLOWED_EXTENSIONS:
                continue

            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    original = f.read()
            except Exception as e:
                print(f"[SKIP] পড়া যায়নি {fpath}: {e}")
                continue

            # টেলিগ্রাম হ্যান্ডেল আপডেট করতে না চাইলে সাময়িকভাবে প্রোটেক্ট করা
            tg_placeholder = "__KEEP_TG_HANDLE_PLACEHOLDER__"
            temp_text = original
            if not UPDATE_TELEGRAM_HANDLE:
                temp_text = temp_text.replace("Gaming_With_Pranto", tg_placeholder)

            updated, cnt = replace_brand_case_preserving(temp_text, OLD_NAME, NEW_NAME)

            if not UPDATE_TELEGRAM_HANDLE:
                updated = updated.replace(tg_placeholder, "Gaming_With_Pranto")

            if cnt > 0 and updated != original:
                # ব্যাকআপ তৈরি
                if CREATE_BACKUP and backup_root:
                    rel_path = os.path.relpath(fpath, base_dir)
                    bk_path = os.path.join(backup_root, rel_path)
                    os.makedirs(os.path.dirname(bk_path), exist_ok=True)
                    shutil.copy2(fpath, bk_path)

                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(updated)

                rel = os.path.relpath(fpath, base_dir)
                print(f"[UPDATED] {rel:<35} | পরিবর্তন: {cnt} বার")
                total_files_updated += 1
                total_replacements += cnt

    print("-" * 55)
    print(f"[DONE] মোট আপডেট হওয়া ফাইল : {total_files_updated}")
    print(f"[DONE] মোট পরিবর্তন সংখ্যা   : {total_replacements}")
    if CREATE_BACKUP and total_files_updated > 0:
        print(f"[BACKUP] ব্যাকআপ সেভ হয়েছে : {backup_root}")
    print("=" * 55)


if __name__ == "__main__":
    main()
