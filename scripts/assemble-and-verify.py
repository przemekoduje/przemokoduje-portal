#!/usr/bin/env python3
"""
Centralny skrypt składania i weryfikacji pakietu produkcyjnego przemokoduje.com.

Właściciel domeny głównej: przemokoduje-portal (niezależny od aplikacji składowych).
Składa czysty katalog `dist/` z równorzędnych aplikacji ekosystemu:
  1. Speakling Desktop (../AI-english_buddy/frontend/build) -> dist/speakling.html + dist/static/...
  2. Speakling Mobile  (../AI-english_buddy/mobile/dist)    -> dist/speakling/mobile/ + dist/mobile/
  3. KeepGoals         (../keepGoals/frontend/dist)         -> dist/keepgoals/
  4. Autopilot         (../autopilot/frontend/dist)         -> dist/autopilot/ (jeśli katalog istnieje)
  5. Portal Hub        (./public)                           -> dist/index.html + zasoby portalu (zawsze nadrzędne!)
"""

import glob
import os
import shutil
import subprocess
import sys

PORTAL_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ECOSYSTEM_ROOT = os.path.dirname(PORTAL_ROOT)
PUBLIC_DIR = os.path.join(PORTAL_ROOT, "public")
DIST_DIR = os.path.join(PORTAL_ROOT, "dist")

# Zasoby z poprzedniej architektury w AI-english_buddy/frontend/build, których NIE kopiujemy ze Speaklinga
SPEAKLING_SKIP_ENTRIES = {
    "index.html",
    "speakling.html",
    "keepgoals",
    "autopilot",
    "speakling",
    "mobile",
    "przemokoduje-favicon.png",
    "przemokoduje-wordmark.jpg",
    ".speakling-commit",
}


def run_cmd(cmd, cwd):
    res = subprocess.run(
        cmd,
        cwd=cwd,
        shell=(os.name == "nt"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return res.returncode, res.stdout.strip(), res.stderr.strip()


def find_sibling(*candidates):
    for name in candidates:
        path = os.path.join(ECOSYSTEM_ROOT, name)
        if os.path.isdir(path):
            return path
    return None


def copy_entry(src, dst):
    if os.path.isdir(src):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)


def is_speakling_cra_html(filepath):
    if not os.path.isfile(filepath):
        return False
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return "/static/js/main." in content and 'id="root"' in content
    except OSError:
        return False


def assemble_speakling():
    sp_dir = find_sibling("AI-english_buddy", "AI-English-Buddy")
    if not sp_dir:
        raise RuntimeError("Nie znaleziono katalogu Speakling (../AI-english_buddy).")

    sp_build = os.path.join(sp_dir, "frontend", "build")
    sp_mobile = os.path.join(sp_dir, "mobile", "dist")

    if not os.path.isdir(sp_build):
        print("[Speakling] Brak frontend/build — uruchamiam npm run build...")
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        env = os.environ.copy()
        env["REACT_APP_API_URL"] = ""
        res = subprocess.run([npm_cmd, "run", "build"], cwd=os.path.join(sp_dir, "frontend"), env=env)
        if res.returncode != 0:
            raise RuntimeError("Błąd budowania Speakling Web (frontend).")

    # 1. Wybierz właściwy plik HTML Speaklinga (czysty CRA index.html lub dotychczasowy speakling.html)
    sp_index = os.path.join(sp_build, "index.html")
    sp_legacy_html = os.path.join(sp_build, "speakling.html")
    if is_speakling_cra_html(sp_index):
        shutil.copy2(sp_index, os.path.join(DIST_DIR, "speakling.html"))
        print("[Speakling] Skopiowano frontend/build/index.html -> dist/speakling.html")
    elif is_speakling_cra_html(sp_legacy_html):
        shutil.copy2(sp_legacy_html, os.path.join(DIST_DIR, "speakling.html"))
        print("[Speakling] Skopiowano frontend/build/speakling.html -> dist/speakling.html")
    else:
        raise RuntimeError(
            "Nie znaleziono poprawnego builda HTML aplikacji Speakling w AI-english_buddy/frontend/build."
        )

    # 2. Skopiuj zasoby statyczne Speaklinga (/static, /logo192.png, itd.)
    for entry in os.listdir(sp_build):
        if entry in SPEAKLING_SKIP_ENTRIES:
            continue
        copy_entry(os.path.join(sp_build, entry), os.path.join(DIST_DIR, entry))

    # 3. Skopiuj Speakling Mobile (Expo Web)
    if not os.path.isfile(os.path.join(sp_mobile, "index.html")):
        raise RuntimeError(
            "Brak zbudowanej wersji mobilnej Speakling w AI-english_buddy/mobile/dist. "
            "Uruchom `cd AI-english_buddy && ./deploy.sh`."
        )

    shutil.copytree(sp_mobile, os.path.join(DIST_DIR, "speakling", "mobile"))
    shutil.copytree(sp_mobile, os.path.join(DIST_DIR, "mobile"))
    print(f"[Speakling] Skopiowano mobile/dist -> dist/speakling/mobile oraz dist/mobile")


def assemble_keepgoals():
    kg_dir = find_sibling("keepGoals", "KeepGoals", "keepgoals")
    if not kg_dir:
        raise RuntimeError("Nie znaleziono katalogu KeepGoals (../keepGoals).")

    kg_frontend = os.path.join(kg_dir, "frontend")
    kg_dist = os.path.join(kg_frontend, "dist")
    if not os.path.isfile(os.path.join(kg_dist, "index.html")):
        print("[KeepGoals] Brak frontend/dist — uruchamiam npm run build...")
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        code, out, err = run_cmd([npm_cmd, "run", "build"], cwd=kg_frontend)
        if code != 0:
            raise RuntimeError(f"Błąd budowania KeepGoals:\n{err}\n{out}")

    shutil.copytree(kg_dist, os.path.join(DIST_DIR, "keepgoals"))
    print(f"[KeepGoals] Skopiowano {kg_dist} -> dist/keepgoals")


def assemble_autopilot():
    ap_dir = find_sibling("autopilot", "Autopilot")
    if not ap_dir:
        print("[Autopilot] Pominięto (brak katalogu ../autopilot).")
        return

    ap_frontend = os.path.join(ap_dir, "frontend")
    ap_dist = os.path.join(ap_frontend, "dist")
    if not os.path.isdir(ap_frontend):
        return

    if not os.path.isfile(os.path.join(ap_dist, "index.html")):
        print("[Autopilot] Brak frontend/dist — uruchamiam npm run build...")
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        code, out, err = run_cmd([npm_cmd, "run", "build"], cwd=ap_frontend)
        if code != 0:
            raise RuntimeError(f"Błąd budowania Autopilot:\n{err}\n{out}")

    shutil.copytree(ap_dist, os.path.join(DIST_DIR, "autopilot"))
    print(f"[Autopilot] Skopiowano {ap_dist} -> dist/autopilot")


def assemble_portal_public():
    if not os.path.isfile(os.path.join(PUBLIC_DIR, "index.html")):
        raise RuntimeError(f"Brak głównego pliku portalu: {PUBLIC_DIR}/index.html")

    for entry in os.listdir(PUBLIC_DIR):
        if entry.startswith("."):
            continue
        copy_entry(os.path.join(PUBLIC_DIR, entry), os.path.join(DIST_DIR, entry))
    print(f"[Portal]    Skopiowano zasoby nadrzędne z {PUBLIC_DIR} -> dist/")


def verify_dist():
    print("=== Weryfikacja integralności pakietu produkcyjnego przemokoduje.com ===")
    errors = []

    portal_index = os.path.join(DIST_DIR, "index.html")
    if not os.path.isfile(portal_index):
        errors.append("Brak pliku głównego portalu: dist/index.html")
    else:
        with open(portal_index, "r", encoding="utf-8", errors="ignore") as f:
            html = f.read()
        if "przemokoduje" not in html:
            errors.append("Plik dist/index.html nie wygląda na stronę główną portalu przemokoduje.com")

    for req_asset in ("przemokoduje-favicon.png", "przemokoduje-wordmark.jpg", "favicon.png"):
        if not os.path.isfile(os.path.join(DIST_DIR, req_asset)):
            errors.append(f"Brak wymaganego zasobu portalu: dist/{req_asset}")

    speakling_html = os.path.join(DIST_DIR, "speakling.html")
    speakling_js = glob.glob(os.path.join(DIST_DIR, "static", "js", "main.*.js"))
    if not is_speakling_cra_html(speakling_html) or not speakling_js:
        errors.append("Brak poprawnej aplikacji Speakling Desktop (dist/speakling.html / dist/static/js/main.*.js)")

    mobile_html = os.path.join(DIST_DIR, "speakling", "mobile", "index.html")
    if not os.path.isfile(mobile_html):
        errors.append("Brak aplikacji Speakling Mobile (dist/speakling/mobile/index.html)")

    kg_html = os.path.join(DIST_DIR, "keepgoals", "index.html")
    kg_js = glob.glob(os.path.join(DIST_DIR, "keepgoals", "assets", "*.js"))
    if not os.path.isfile(kg_html) or not kg_js:
        errors.append("Brak aplikacji KeepGoals (dist/keepgoals/index.html / dist/keepgoals/assets/*.js)")

    ap_dir = find_sibling("autopilot", "Autopilot")
    ap_js = glob.glob(os.path.join(DIST_DIR, "autopilot", "assets", "*.js"))
    if ap_dir and (not os.path.isfile(os.path.join(DIST_DIR, "autopilot", "index.html")) or not ap_js):
        errors.append("Brak aplikacji Autopilot (dist/autopilot/index.html / dist/autopilot/assets/*.js)")

    if errors:
        print("\n[BLOKADA WDROŻENIA] Wykryto naruszenie integralności pakietu:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print(f"[OK] Portal główny:        {portal_index}")
    print(f"[OK] Speakling Desktop:    {os.path.basename(speakling_js[0])}")
    print(f"[OK] Speakling Mobile:     {mobile_html}")
    print(f"[OK] KeepGoals:            {os.path.basename(kg_js[0])}")
    if ap_js:
        print(f"[OK] Autopilot:            {os.path.basename(ap_js[0])}")
    print("=== Integralność całego ekosystemu przemokoduje.com potwierdzona! ===")


def main():
    if os.path.isdir(DIST_DIR):
        shutil.rmtree(DIST_DIR)
    os.makedirs(DIST_DIR, exist_ok=True)

    try:
        assemble_speakling()
        assemble_keepgoals()
        assemble_autopilot()
        assemble_portal_public()
        verify_dist()
    except Exception as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
