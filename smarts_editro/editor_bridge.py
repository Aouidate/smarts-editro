from dataclasses import dataclass
from typing import Optional


@dataclass
class EditorPayload:
    """Payload coming from a future browser-based chemical editor."""

    source: str
    value: str


class EditorBridge:
    """Abstraction layer for future Ketcher/JSME integration."""

    def available(self) -> bool:
        return False

    def get_payload(self) -> Optional[EditorPayload]:
        return None
