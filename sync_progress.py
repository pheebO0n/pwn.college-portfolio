#!/usr/bin/env python3
"""Fetch pwn.college progress and write progress.json."""
import json
import os
from datetime import datetime, timezone
from pwncollege import PWNClient


def get_dojo_names(client):
    data = client.do_request("pwncollege_api/v1/dojos").json()
    dojos = data.get("dojos", [])
    # Handle both ["dojo-name"] and [{"id": "...", "name": "..."}]
    names = []
    for d in dojos:
        if isinstance(d, str):
            names.append(d)
        elif isinstance(d, dict):
            names.append(d.get("name") or d.get("id"))
    return names


def main():
    email = os.environ["PWN_EMAIL"]
    password = os.environ["PWN_PASSWORD"]
    client = PWNClient(email=email, password=password)
    client.session.headers.update({
    "Accept": "application/json",
    "Content-Type": "application/json",
    })

    dojos_out = []
    for dojo_name in get_dojo_names(client):
        modules_resp = client.do_request(
            f"pwncollege_api/v1/dojos/{dojo_name}/modules"
        ).json()
        modules = modules_resp.get("modules", [])

        modules_out = []
        for module in modules:
            module_id = module.get("id")
            module_name = module.get("name", module_id)
            challenges = module.get("challenges", [])

            challenge_list = []
            solved_count = 0
            for ch in challenges:
                ch_name = ch.get("name") or ch.get("id") or "unknown"
                ch_id = ch.get("id")
                solved = bool(ch_id in solved_ids) if ch_id else bool(ch.get("solved_by_me") or ch.get("solved"))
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
    print("Wrote progress.json")


if __name__ == "__main__":
    main()
