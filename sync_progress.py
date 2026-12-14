#version 3
#!/usr/bin/env python3
"""Fetch pwn.college progress and write progress.json."""
import json
import os
import requests
from datetime import datetime, timezone
from pwncollege import PWNClient


def get_dojo_names(client):
    data = client.do_request("pwncollege_api/v1/dojos").json()
    dojos = data.get("dojos", [])
    result = []
    for d in dojos:
        if isinstance(d, str):
            result.append((d, d))
        elif isinstance(d, dict):
            # 'id' (or 'slug') is used for the API URL, 'name' is for display
            dojo_id = d.get("id") or d.get("slug") or d.get("name")
            dojo_name = d.get("name") or dojo_id
            result.append((dojo_id, dojo_name))
    return result

def main():
    email = os.environ["PWN_EMAIL"]
    password = os.environ["PWN_PASSWORD"]
    client = PWNClient(email=email, password=password)

    # Reuse the authenticated session from the client for raw API calls
    session = client.session
    session.headers.update({
        "Accept": "application/json",
        "Content-Type": "application/json",
    })

    dojos_out = []
    dojos_data = session.get(
        "https://pwn.college/pwncollege_api/v1/dojos"
        ).json().get("dojos", [])

    for d in dojos_data:
        if isinstance(d, str):
            dojo_id = d
            dojo_name = d
        else:
            dojo_id = d.get("slug") or d.get("id") or d.get("name")
            dojo_name = d.get("name") or dojo_id

        # Fetch modules using the authenticated session
        r = session.get(
            f"https://pwn.college/pwncollege_api/v1/dojos/{dojo_id}/modules"
        )
        r.raise_for_status()
        modules = r.json().get("modules", [])

        # Fetch solves for this dojo (current user)
        rs = session.get(
            f"https://pwn.college/pwncollege_api/v1/dojos/{dojo_id}/solves"
        )
        rs.raise_for_status()
        solves = rs.json().get("solves", [])
        solved_ids = {
            s.get("challenge_id") or s.get("id")
            for s in solves
            if s.get("challenge_id") or s.get("id")
        }

        modules_out = []
        for module in modules:
            module_id = module.get("id")
            module_name = module.get("name", module_id)
            challenges = module.get("challenges", [])

            challenge_list = []
            solved_count = 0
            for ch in challenges:
                ch_id = ch.get("id")
                ch_name = ch.get("name") or ch_id or "unknown"
                solved = bool(ch_id in solved_ids) if ch_id else False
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

    # --- ONLY ADDED CHECK BELOW ---
    if os.path.exists("progress.json"):
        try:
            with open("progress.json", "r", encoding="utf-8") as f:
                old_dojos = json.load(f).get("dojos")
            if old_dojos == dojos_out:
                print("No progress update")
                return
        except Exception:
            pass
    # -------------------------------

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dojos": dojos_out,
    }
    with open("progress.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print("Wrote progress.json")


if __name__ == "__main__":
    main()
if __name__ == "__main__":

    main()
    main()
