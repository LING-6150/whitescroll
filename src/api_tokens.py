"""Password-protected project tokens. Only encrypted data is written to disk."""
from base64 import b64decode, b64encode
from getpass import getpass, GetPassWarning
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import warnings

from .planner import ROOT, TMP, encode
from .settings import DEFAULT_MODELS, valid_key

# run.cmd uses a shared interpreter. Keep optional dependencies in this checkout.
DEPENDENCIES = ROOT / ".venv" / "whitescroll"
if DEPENDENCIES.is_dir():
    sys.path.insert(0, str(DEPENDENCIES))

try:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
except ImportError:
    # Using local models, session keys and environment keys needs no extra packages.
    AESGCM = None

HEADER = {"version": 1, "cipher": "AES-256-GCM", "kdf": "Argon2id"}
# Version 1 authenticates this exact byte string, independent of the JSON formatter.
CONTEXT = b'Whitescroll/api-tokens.json/{"version":1,"cipher":"AES-256-GCM","kdf":"Argon2id"}'


class TokenError(ValueError):
    """Safe to report to the local user without disclosing input or file contents."""


def _cipher(password, salt):
    if AESGCM is None:
        raise TokenError("Install token encryption support with run.cmd dependencies.")
    if not isinstance(password, str) or not password.strip() or len(password) > 1024:
        raise TokenError("Enter the master password.")
    # RFC 9106's 64 MiB profile. Version 1 fixes the cost independently of file input.
    kdf = Argon2id(salt=salt, length=32, iterations=3, lanes=4, memory_cost=65536)
    return AESGCM(kdf.derive(password.encode("utf-8")))


def _unique_fields(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError()
    return data


def _read(path):
    try:
        with path.open("rb") as stream:
            raw = stream.read(131073)
        if len(raw) > 131072:
            raise ValueError()
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_fields)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError):
        raise TokenError("Cannot read api-tokens.json. Check the file and its permissions.") from None


def _validate(keys):
    if not isinstance(keys, dict) or keys.keys() - DEFAULT_MODELS.keys():
        raise TokenError("Invalid API token file or unsupported format.")
    if any(key != "" and not valid_key(key) for key in keys.values()):
        raise TokenError("Invalid API key in the token file.")
    return {p: key for p, key in keys.items() if key}


def read_encrypted(path):
    data = _read(path)
    if not isinstance(data, dict) or "version" not in data:
        if _validate(data):
            raise TokenError("Plaintext API keys found. Run .\\run.cmd encrypt-tokens to protect them.")
        return None
    if (type(data["version"]) is not int or data.keys() != HEADER.keys() | {"payload"}
            or any(data[k] != v for k, v in HEADER.items())):
        raise TokenError("Unsupported API token file format.")
    if data["payload"] is None:
        return None
    try:
        blob = b64decode(data["payload"], validate=True)
        if len(blob) < 16 + 12 + 16 or b64encode(blob).decode("ascii") != data["payload"]:
            raise ValueError()
        return blob
    except (TypeError, ValueError):
        raise TokenError("Invalid encrypted API token data.") from None


def _decrypt(blob, password):
    cipher = _cipher(password, blob[:16])
    try:
        data = cipher.decrypt(blob[16:28], blob[28:], CONTEXT)
        return _validate(json.loads(data, object_pairs_hook=_unique_fields))
    except (InvalidTag, ValueError, RecursionError):
        raise TokenError("Incorrect master password or damaged token file.") from None


def _write(path, keys, password):
    blob = None
    if keys:
        salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
        blob = salt + nonce + _cipher(password, salt).encrypt(nonce, encode(keys), CONTEXT)
    data = dict(HEADER, payload=b64encode(blob).decode("ascii") if blob else None)
    # Write only ciphertext. Atomic replacement requires the same filesystem.
    try:
        TMP.mkdir(exist_ok=True)
        parent = TMP if TMP.stat().st_dev == path.parent.stat().st_dev else path.parent
        with TemporaryDirectory(dir=parent) as directory:
            temporary = Path(directory) / "api-tokens.json"
            with open(temporary, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
                stream.write(encode(data) + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
            temporary.replace(path)
    except OSError:
        raise TokenError("Cannot save api-tokens.json. Check folder permissions.") from None
    return blob


class TokenStore:
    """The server keeps only unlocked provider keys. Each file edit requires the password."""
    def __init__(self, path):
        self.path = path
        self.blob = read_encrypted(path)
        self.keys = {}

    @property
    def state(self):
        if self.blob is None:
            return "empty"
        return "unlocked" if self.keys else "locked"

    def update(self, payload):
        action = payload.get("action")
        fields = {"unlock": {"password"}, "lock": set(), "remove": {"provider", "password"},
                  "save": {"provider", "key", "password"}}
        if not isinstance(action, str) or action not in fields or payload.keys() != fields[action] | {"action"}:
            raise TokenError("Invalid token operation.")
        if action == "lock":
            self.keys = {}
            return
        provider = payload.get("provider")
        if "provider" in payload and (not isinstance(provider, str) or provider not in DEFAULT_MODELS):
            raise TokenError("Choose an API provider.")
        if action == "save" and not valid_key(payload["key"]):
            raise TokenError("Enter an API key without spaces or line breaks.")
        if read_encrypted(self.path) != self.blob:
            raise TokenError("The token file changed outside Whitescroll. Restart before continuing.")
        password = payload["password"]
        if self.blob is None:
            if action != "save":
                raise TokenError("There are no saved keys.")
            if not isinstance(password, str) or len(password.strip()) < 12:
                raise TokenError("Use at least 12 characters for the master password.")
            keys = {}
        else:
            keys = _decrypt(self.blob, password)
        if action == "save":
            keys[provider] = payload["key"]
        elif action == "remove":
            if provider not in keys:
                raise TokenError("This provider has no saved key.")
            del keys[provider]
        if action != "unlock":
            self.blob = _write(self.path, keys, password)
        self.keys = keys


def prompt_password(prompt="Master password: "):
    if not sys.stdin.isatty():
        raise TokenError("Open an interactive terminal to enter the master password.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        try:
            return getpass(prompt)
        except (EOFError, GetPassWarning, OSError):
            raise TokenError("Could not read a hidden password from the terminal.") from None


def encrypt_legacy(path):
    keys = _validate(_read(path))
    if not keys:
        raise TokenError("No plaintext keys found. Save a key in Model settings.")
    password = prompt_password("New master password (at least 12 characters): ")
    if len(password.strip()) < 12 or password != prompt_password("Confirm master password: "):
        raise TokenError("Use matching passwords of at least 12 characters.")
    _write(path, keys, password)
