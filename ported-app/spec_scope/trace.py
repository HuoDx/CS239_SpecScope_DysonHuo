"""Observable, redacted run log; hidden reasoning is never recorded."""
import os
import re

SECRET = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|AUTH", re.I)
KEYLIKE = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}")


def redact(text):
    for name, value in os.environ.items():
        if len(value) >= 8 and SECRET.search(name):
            text = text.replace(value, "[REDACTED]")
    return KEYLIKE.sub("[REDACTED]", text)


class Trace:
    def __init__(self, listener=None):
        self.events, self.listener = [], listener

    def add(self, actor, kind, data):
        event = {"actor": actor, "kind": kind, "data": data}
        self.events.append(event)
        if self.listener:
            self.listener(event)
