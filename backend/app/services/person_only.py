PERSON_ONLY = ("view.terminal", "view.newterminal", "agent.claudecode", "agent.chat", "terminal.", "claudecode.", "chat.", "cloud.set",
               "password.set", "password.remove")


def person_only(cid: str) -> bool:
    return str(cid).strip().lower().startswith(PERSON_ONLY)


def reaches_person_only(prefix: str) -> bool:
    p = str(prefix).strip().lower()
    return bool(p) and (p.startswith(PERSON_ONLY) or any(word.startswith(p) for word in PERSON_ONLY))
