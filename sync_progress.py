#!/usr/bin/env python3
"""Fetch pwn.college progress and write progress.json."""
import json
import os
import sys
from datetime import datetime, timezone

from pwncollege import PWNClient


def attr(obj, *names, default=None):
    """Return the first attribute present on obj from names."""
    for name in names:
        if hasattr(obj, name):
            value = getattr(obj, name)
            return value() if callable(value) else value
    return default


def main():
    email = os.environ.get("PWN_EMAIL")
    password = os.environ.get("PWN_PASSWORD")
    if not email or not password:
        sys.exit("PWN_EMAIL and PWN_PASSWORD environment variables must be set")

    client = PWNClient(email=email, password=password)

    dojos_out = []
    dojos = client.get_dojos()
    print(f"Found {len(dojos)} dojos")

    for dojo in dojos:
        dojo_id = attr(dojo, "id", "dojo_id")
        dojo_name = attr(dojo, "name", "title", default=str(dojo_id))
        print(f"  Dojo: {dojo_name}")

        modules_out = []
        modules = client.get_modules(dojo_id)
        for module in modules:
            module_id = attr(module, "id", "module_id")
            module_name = attr(module, "name", "title", default=str(module_id))

            challenges = client.get_challenges(dojo_id, module_id)
            challenge_list = []
            solved_count = 0

            for ch in challenges:
                ch_name = attr(ch, "name", "title", default="unknown")
                solved = bool(attr(ch, "solved_by_me", "solved", default=False))
                if solved:
                    solved_count += 1
                challenge_list.append({"name": ch_name, "solved": solved})

            modules_out.append({
                "name": module_name,
                "solved": solved_count,
                "total": len(challenge_list),
                "challenges": challenge_list,
            })

        dojos_out.append({"name": dojo_name, "modules": modules_out})

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dojos": dojos_out,
    }

    with open("progress.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    total_solved = sum(
        m["solved"] for d in dojos_out for m in d["modules"]
    )
    print(f"Wrote progress.json — {total_solved} challenges solved")


if __name__ == "__main__":
    main()
