#!/usr/bin/env python3
"""
Vault and encryption invariants — four checks, each from a bug that
happened on 14 November, not from a design that might.

1. gov.accord_vault_state_resets_at_boot
   VaultProvider.boot() clears every per-user field before reading the
   new user's. Without it, backupState "yes" from one account leaked to
   the next and told a link user their keys needed reloading.

2. gov.accord_key_backup_read_is_one_place
   The read of /api/auth/key-backup lives in VaultProvider (and the
   founder-only ceremony page, which writes). A component that fetches
   the same server fact holds a second copy that outlives the user.

3. gov.accord_a_failed_check_is_not_a_no
   No gate on a destructive action may be computed from a non-ok
   response. The key-backup 401 was read as "no backup" and offered the
   prompt that would overwrite the key it was meant to restore.

4. gov.accord_no_setup_prompt_for_an_account_with_a_key
   Setup makes a NEW key, and a new key cannot open data the old one
   encrypted (encrypt-trap, 30 Nov). So:
   a. No component prompts for setup or links to it. (The founder's
      prompt linked to /signup/keys, a page that does not exist.)
   b. The only link to /settings/encrypt is the Settings card inside
      {needsSetup && (...)}.
   c. needsSetup requires serverKeyState === "none": vault-key said this
      account has no key anywhere. A failed read is not a "none" (see 3).
   Replaces gov.accord_encryption_prompt_is_founder_only, which asked
   only that the file contain the word isFounder. In EncryptionReminder
   that word gated the setup prompt, never recovery: recovery is for
   anyone with a backup (PLAN accord.the_password_is_the_gate, 15 Nov),
   including the non-founder test account, so founder-gating it would
   lock that account out of its PIN unlock.
"""
import os
import re
import sys
from pathlib import Path

ACCORD = Path(os.environ.get("ACCORD_ROOT", "/home/bosly_accord/bosly-1.0"))
COMP = ACCORD / "components"
failures = []

# 1. VaultProvider resets per-user state at the top of boot()
vp = COMP / "VaultProvider.tsx"
if vp.exists():
    t = vp.read_text(encoding="utf-8", errors="ignore")
    boot_at = t.find("const boot = useCallback")
    if boot_at == -1:
        failures.append("1. VaultProvider has no boot()")
    else:
        head = t[boot_at:boot_at + 900]
        for field, setter in [
            ("aesKey", 'setAesKey(null)'),
            ("hasKeys", 'setHasKeys(false)'),
            ("backupState", 'setBackupState("unknown")'),
            ("userId", 'setUserId(null)'),
        ]:
            if setter not in head:
                failures.append(f"1. boot() does not reset {field} ({setter})")
else:
    failures.append("1. VaultProvider.tsx missing")

# 2. key-backup reads live in VaultProvider only
ALLOWED = {"components/VaultProvider.tsx"}
for p in COMP.rglob("*.tsx"):
    rel = str(p.relative_to(ACCORD))
    text = p.read_text(encoding="utf-8", errors="ignore")
    if "/api/auth/key-backup" in text and rel not in ALLOWED:
        failures.append(f"2. {rel} fetches key-backup outside VaultProvider")

# 3. no destructive gate set from a non-ok response
for p in COMP.rglob("*.tsx"):
    text = p.read_text(encoding="utf-8", errors="ignore")
    # a fetch whose .ok is not checked, immediately followed by a set*
    for m in re.finditer(r"const (\w+) = await fetch\((.{0,200}?)key-backup", text, re.S):
        name = m.group(1)
        window = text[m.start():m.start() + 600]
        if f"{name}.ok" not in window and f"{name}?.ok" not in window:
            failures.append(
                f"3. {p.relative_to(ACCORD)}: fetch {name} of key-backup "
                f"does not check .ok before deciding"
            )

# 4. no setup prompt for an account that has a key
def code_only(text):
    """Drop /* */ blocks and whole-line // comments; keep everything else."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return "\n".join(l for l in text.split("\n") if not l.lstrip().startswith("//"))

SETUP = re.compile(
    r"Your data isn(?:'|&apos;|&rsquo;)t encrypted yet"
    r"|Complete your encryption"
    r"|['\"`]/signup/keys\b"
    r"|['\"`]/settings/encrypt\b"
    r"|\bgenerateKeys\s*\("
)
# 4a. components: no setup prompt, link or key-making (VaultProvider makes
# a key only on a definite "none" and the server refuses otherwise).
for p in COMP.rglob("*.tsx"):
    if p.name == "VaultProvider.tsx":
        continue
    m = SETUP.search(code_only(p.read_text(encoding="utf-8", errors="ignore")))
    if m:
        failures.append(f"4a. {p.relative_to(ACCORD)} prompts for setup ({m.group(0)})")

# 4b. app/: the only link to the setup page is the needsSetup card.
APP = ACCORD / "app"
SETTINGS = APP / "settings" / "page.tsx"
for p in list(APP.rglob("*.tsx")) + list(APP.rglob("*.ts")):
    if "_archived" in p.parts or p.parent == APP / "settings" / "encrypt":
        continue
    text = code_only(p.read_text(encoding="utf-8", errors="ignore"))
    for m in re.finditer(r"['\"`](/settings/encrypt|/signup/keys)\b", text):
        before = text[:m.start()]
        opened = before.rfind("{needsSetup && (")
        if p != SETTINGS or m.group(1) != "/settings/encrypt" or opened < 0 or ")}" in before[opened:]:
            failures.append(f"4b. {p.relative_to(ACCORD)} links to {m.group(1)} outside the needsSetup card")
if not SETTINGS.exists():
    failures.append("4b. app/settings/page.tsx missing")

# 4c. needsSetup needs a definite "none" from vault-key.
if vp.exists():
    t = vp.read_text(encoding="utf-8", errors="ignore")
    rules = [l for l in t.split("\n") if re.search(r"\bneedsSetup\s*:", l)
             and not re.search(r"needsSetup\s*:\s*(boolean|false)\b", l)]
    if not rules or not all(re.search(r"serverKeyState\s*===\s*[\"']none[\"']", l) for l in rules):
        failures.append('4c. needsSetup does not require serverKeyState === "none"')
    if re.search(r"needsSetup\s*:\s*true\b", t):
        failures.append("4c. a needsSetup: true default prompts setup with nothing known")

if failures:
    print("FAIL gov.accord_vault_and_encryption_invariants")
    for f in failures:
        print("  " + f)
    sys.exit(1)

print("PASS gov.accord_vault_and_encryption_invariants")
print("  boot resets per-user state")
print("  key-backup read is one place")
print("  no destructive gate from a non-ok response")
print("  no setup prompt for an account that has a key")
