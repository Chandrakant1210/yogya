"""Create a local OPA service token without printing it or rotating existing secrets."""

import re
import secrets

from dotenv import dotenv_values

from app.core.config import BACKEND_DIR


def main():
    path = BACKEND_DIR / ".env"
    if not path.is_file():
        raise SystemExit("Local .env is missing.")
    values = dotenv_values(path)
    if "YOGYA_OPA_TOKEN" in values:
        if not re.fullmatch(r"[0-9a-f]{64}", values.get("YOGYA_OPA_TOKEN") or ""):
            raise SystemExit("Existing policy token is invalid; review privately.")
        print("PASS: Existing local policy token retained")
        return

    if values.get("YOGYA_OPA_URL") not in (None, "http://127.0.0.1:8181"):
        raise SystemExit("Existing OPA URL differs from local configuration.")
    content = path.read_text(encoding="utf-8")
    temp = path.with_name(".env.policy.tmp")
    if temp.exists():
        raise SystemExit("Temporary credential file exists; review privately.")
    extra = ""
    if "YOGYA_OPA_URL" not in values:
        extra += "YOGYA_OPA_URL=http://127.0.0.1:8181\n"
    extra += "YOGYA_OPA_TOKEN=" + secrets.token_hex(32) + "\n"
    temp.write_text(content.rstrip() + "\n" + extra, encoding="utf-8", newline="\n")
    temp.replace(path)
    print("PASS: Local OPA service token generated")


if __name__ == "__main__":
    main()
