"""Identity rules: person keys, special owners, task normalization, item ids. Pure functions."""

import hashlib
import re
import unicodedata
from collections.abc import Iterable

UNASSIGNED = "unassigned"
_GROUP_PREFIX = "group:"
_AMBIGUOUS_PREFIX = "ambiguous:"

ID_LENGTH = 8
_ARTICLES = frozenset({"a", "an", "the"})
_APOSTROPHES = "'’‘`"


def person_key(full_name: str) -> str:
    """Identity of a person: full name, lowercased, whitespace collapsed."""
    return " ".join(full_name.lower().split())


# --- special owners ----------------------------------------------------------------------------


def group_owner(word: str) -> str:
    """Owner key for a group such as Everyone, Team, All."""
    return _GROUP_PREFIX + " ".join(word.lower().split())


def ambiguous_owner(first_name: str) -> str:
    """Owner key for a bare first name matching more than one attendee."""
    return _AMBIGUOUS_PREFIX + " ".join(first_name.lower().split())


def is_group_owner(owner_key: str) -> bool:
    return owner_key.startswith(_GROUP_PREFIX)


def is_ambiguous_owner(owner_key: str) -> bool:
    return owner_key.startswith(_AMBIGUOUS_PREFIX)


def is_special_owner(owner_key: str) -> bool:
    """True for owners that are not a real person: unassigned, group:*, ambiguous:*."""
    return owner_key == UNASSIGNED or is_group_owner(owner_key) or is_ambiguous_owner(owner_key)


# --- task normalization and ids ----------------------------------------------------------------


def _strip_punctuation(text: str) -> str:
    # Apostrophes vanish ("don't" == "dont"); other punctuation separates words.
    text = text.translate({ord(c): None for c in _APOSTROPHES})
    return "".join(" " if unicodedata.category(c).startswith("P") else c for c in text)


def normalized_task(task: str, remove: Iterable[str] = ()) -> str:
    """Canonical form of a task used for identity and matching.

    Lowercase; any phrases in `remove` (the owner and due phrases) taken out; punctuation
    removed; one leading "to" then one leading article (a, an, the) dropped; whitespace
    collapsed. Not idempotent (a second pass may drop another leading "to"), so normalize once.
    """
    text = unicodedata.normalize("NFKC", task).lower()
    for phrase in remove:
        phrase = unicodedata.normalize("NFKC", phrase).lower().strip()
        if phrase:
            text = re.sub(re.escape(phrase), " ", text)
    words = _strip_punctuation(text).split()
    if words and words[0] == "to":
        words = words[1:]
    if words and words[0] in _ARTICLES:
        words = words[1:]
    return " ".join(words)


def _digest(owner_key: str, task: str) -> str:
    return hashlib.sha256(f"{owner_key}|{normalized_task(task)}".encode()).hexdigest()


def item_id(owner_key: str, task: str, length: int = ID_LENGTH) -> str:
    """First `length` hex chars of SHA-256 over `owner_key|normalized_task`.

    Due date, source, status and meeting date are never part of the id. `task` is normalized
    here; pass the task text, not an already normalized string.
    """
    if not 1 <= length <= 64:
        raise ValueError("length must be between 1 and 64")
    return _digest(owner_key, task)[:length]


def assign_ids(pairs: Iterable[tuple[str, str]]) -> dict[tuple[str, str], str]:
    """Ids for distinct (owner_key, task) items, extending colliding ids from 8 to 12 chars.

    Items whose 8-char ids collide all get 12 chars (and so on, in steps of 4, if 12 still
    collide). Two pairs that normalize to the same identity are the same item and share an id.
    The result is keyed by the pairs as given.
    """
    by_identity: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for pair in dict.fromkeys(pairs):
        by_identity.setdefault((pair[0], normalized_task(pair[1])), []).append(pair)
    # Identities are already normalized, so hash them directly.
    digests = {
        identity: hashlib.sha256(f"{identity[0]}|{identity[1]}".encode()).hexdigest()
        for identity in by_identity
    }

    lengths = dict.fromkeys(digests, ID_LENGTH)
    while True:
        seen: dict[str, list[tuple[str, str]]] = {}
        for identity, length in lengths.items():
            seen.setdefault(digests[identity][:length], []).append(identity)
        clashes = [group for group in seen.values() if len(group) > 1]
        if not clashes:
            break
        for group in clashes:
            for identity in group:
                if lengths[identity] >= 64:
                    raise ValueError("unresolvable item id collision")
                lengths[identity] = min(lengths[identity] + 4, 64)

    result: dict[tuple[str, str], str] = {}
    for identity, pairs_for_identity in by_identity.items():
        for pair in pairs_for_identity:
            result[pair] = digests[identity][: lengths[identity]]
    return result
