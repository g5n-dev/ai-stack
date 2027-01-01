"""A single, batch-scoped Qwen service. No daemon, port or model cache.

Only the generation CLI uses this module. Static verification and local
training do not require the server. In CI the private directory holds all
downloaded files, the server's home, and its Unix socket.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import platform
import signal
import socket
import subprocess
import tarfile
import tempfile
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from processor.writing import BASE, FIELDS, REVISION, VERSION
from processor.writing_model import valid


@dataclass(frozen=True)
class Asset:
    name: str
    url: str
    size: int
    sha256: str


RUNTIME = Asset(
    "llama35.tar.gz",
    "https://github.com/ggml-org/llama.cpp/releases/download/b13759/llama-b13759-bin-ubuntu-x64.tar.gz",
    24_869_709,
    "4971de8851e40a2cc83d5ef77eac2f8757a36dfe4aea43cddb50bfc48c9b08f9",
)
_BASE_URL = (
    "https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF/resolve/"
    "6ab461498e2023f6e3c1baea90a8f0fe38ab64d0/"
)


def _variant(quantization: str, size: int, digest: str) -> Asset:
    name = f"Qwen3.5-0.8B-{quantization}.gguf"
    return Asset(name, _BASE_URL + name, size, digest)


QUANTIZATIONS = {
    "Q4_K_M": _variant(
        "Q4_K_M", 532_517_120, "bd258782e35f7f458f8aced1adc053e6e92e89bc735ba3be89d38a06121dc517"
    ),
    "Q6_K": _variant(
        "Q6_K", 639_029_504, "8408c5c222111cec253682b49eece2a02ed641ded68490001ec4ee160e71098e"
    ),
    "Q8_0": _variant(
        "Q8_0", 811_843_840, "0ad885ffd4bb022fc4f0d33a3308fa108ef8613159d3b3a67e23abca056b7a6c"
    ),
}
WEIGHTS = QUANTIZATIONS["Q8_0"]
TOKENS = {"guide": 260, "feature": 420, "diagram": 200, "layout": 4, "event": 4}
MAX_RESPONSE = 128 * 1024
RELEASE = Path(__file__).resolve().parents[1] / "models" / "qwen35-writer"
ADAPTER = "reader-f16.gguf"


class WriterError(RuntimeError):
    """No model content or request data should reach CI logs."""


@contextmanager
def handle_termination():
    """Let the enclosing batch's finally blocks reap the child on SIGTERM."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return

    def terminate(signum, frame):
        raise SystemExit(128 + signum)

    previous = signal.signal(signal.SIGTERM, terminate)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, previous)


def load_release(directory: Path = RELEASE) -> tuple[Path, str]:
    """Use only this repo's adapter, for the exact inference stack it was tested on."""
    path = directory / ADAPTER
    try:
        data = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        meta = data["adapter"]
        if (
            data["base"],
            data["revision"],
            data["recipe"],
            data["parameters"],
            data["weights_sha256"],
            data["runtime_sha256"],
            meta["file"],
        ) != (BASE, REVISION, VERSION, 1_597_440, WEIGHTS.sha256, RUNTIME.sha256, ADAPTER):
            raise WriterError("different writer recipe")
        if not (
            3_194_880 < meta["bytes"] < 3_230_000 and valid(path, meta["bytes"], meta["sha256"])
        ):
            raise WriterError("adapter integrity check failed")
        return path, meta["sha256"]
    except (OSError, TypeError, ValueError, KeyError):
        raise WriterError("missing or invalid writer release") from None


def _remaining(deadline: float) -> float:
    left = deadline - time.monotonic()
    if left <= 0:
        raise TimeoutError("writer budget exhausted")
    return left


def _asset(asset: Asset, folder: Path, deadline: float, local: Path | None) -> Path:
    if local is not None:
        path = local.resolve() / asset.name
        if not valid(path, asset.size, asset.sha256):
            raise WriterError(f"invalid local asset: {asset.name}")
        return path

    import requests

    path = folder / asset.name
    for attempt in range(2):
        timeout = min(35, _remaining(deadline))
        try:
            digest = hashlib.sha256()
            with requests.get(
                asset.url, stream=True, timeout=(min(10, timeout), timeout)
            ) as response:
                response.raise_for_status()
                with path.open("wb") as out:
                    for chunk in response.iter_content(1024 * 1024):
                        _remaining(deadline)
                        if out.tell() + len(chunk) > asset.size:
                            raise WriterError(f"oversized asset: {asset.name}")
                        digest.update(chunk)
                        out.write(chunk)
            if path.stat().st_size != asset.size or digest.hexdigest() != asset.sha256:
                raise WriterError(f"unverified asset: {asset.name}")
            return path
        except requests.RequestException:
            if attempt or _remaining(deadline) < 10:
                raise WriterError(f"failed to download {asset.name}") from None
    raise WriterError("download aborted")


def _unpack(archive: Path, folder: Path) -> Path:
    """Only executable/CPU libraries inside the verified release, no links outside it."""
    runtime = folder / "llama-b13759"
    with tarfile.open(archive, "r:gz") as bundle:
        for member in bundle:
            path = Path(member.name)
            if path.parent != Path(runtime.name):
                continue
            if path.name != "llama-server" and not (
                path.name.startswith(
                    ("libggml", "libllama.", "libllama-server-", "libllama-common.", "libmtmd.")
                )
                and ".so" in path.name
            ):
                continue
            if not member.isfile() and not (
                member.issym() and Path(member.linkname).name == member.linkname
            ):
                raise WriterError("invalid runtime member")
            bundle.extract(member, folder, filter="data")
    binary = runtime / "llama-server"
    if not binary.is_file() or binary.is_symlink() or not os.access(binary, os.X_OK):
        raise WriterError("missing llama-server")
    return binary


_FORMS = {
    "guide": ('word{12,46} "？"', 'word{32,89} "。"', 'word{24,82} "。"'),
    "feature": (
        'text "？"?',
        'text ("。" | "？") sentence',
        'text "？"?',
        "sentence sentence sentence?",
        'text "？"',
        "sentence sentence",
    ),
    "diagram": (
        "word{4,28}",
        '("流程" | "并列")',
        "point",
        "point",
        "point",
        'word{10,44} "。"',
    ),
}


def _grammar(task: str) -> str:
    """Bound the response shape in the decoder. Never fill in missing prose."""
    if task == "layout":
        return 'root ::= "A" | "B"\n'
    if task == "event":
        return 'root ::= "release" | "beta" | "none"\n'
    fields = zip(FIELDS[task].values(), _FORMS[task], strict=True)
    lines = [f'"{label}：" {form}' for label, form in fields]
    root = "root ::= " + r' "\n" '.join(lines) + r' "\n"?' + "\n"
    if task == "guide":
        # A single concrete answer and check. A required second sentence
        # often leads to an extra claim not present in a short abstract.
        return root + "word ::= [一-鿿a-zA-Z0-9% ，、（）“”《》._-]"
    if task == "diagram":
        # Do not let a slash start a command or another field. Quantities
        # belong to verified comparison cards, not a generated illustration.
        return (
            root
            + r'point ::= [一-鿿]{2,7} " / " [一-鿿] word{4,28} "。"?'
            + "\n"
            + "word ::= [一-鿿a-zA-Z ，、（）“”《》-]"
        )
    # Allow dotted versions and module names, exclude new labels and markup.
    return (
        root
        + r'text ::= ([^\r\n。？！【】<>|`{}：:;；.!?] | "." [a-zA-Z0-9])+'
        + "\n"
        + 'sentence ::= text "。"'
    )


class _Socket(http.client.HTTPConnection):
    def __init__(self, path: Path, timeout: float):
        super().__init__("localhost", timeout=timeout)
        self.path = path

    def connect(self) -> None:
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


class WriterServer:
    """Starts lazily on the first eligible item. Always use as a context manager."""

    def __init__(
        self,
        adapter: Path | None,
        *,
        budget: int,
        local: Path | None = None,
        threads: int = 4,
        constrain: bool = True,
        trial_quantization: str | None = None,
        request_timeout: int = 90,
    ):
        # Local measurements use the same service and adapter. A refresh
        # always downloads only the exact variant in the release manifest.
        offline = local is not None and not (os.getenv("CI") or os.getenv("GITHUB_ACTIONS"))
        if trial_quantization is not None and not offline:
            raise WriterError("weight comparisons require local files outside CI")
        if not 1 <= request_timeout <= 600 or (request_timeout != 90 and not offline):
            raise WriterError("custom timeout requires local files outside CI (1-600 seconds)")
        self.request_timeout = request_timeout
        self.weights = QUANTIZATIONS[trial_quantization] if trial_quantization else WEIGHTS
        self.adapter = adapter
        self.budget = budget
        self.local = local
        self.threads = max(1, min(threads, os.cpu_count() or 1))
        self.constrain = constrain
        self.deadline = 0.0
        self.process: subprocess.Popen | None = None
        self.directory: tempfile.TemporaryDirectory | None = None
        self.closed = False
        self.starts = 0
        self.requests = 0
        self.output_tokens = 0
        self.startup_s = 0.0

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            if self.process and self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait(timeout=4)
        finally:
            if self.directory:
                self.directory.cleanup()

    def _start(self):
        if platform.system() != "Linux" or platform.machine() != "x86_64":
            raise WriterError("the pinned runtime requires Linux x86-64")
        now = time.monotonic()
        self.deadline = now + self.budget
        self.directory = tempfile.TemporaryDirectory(prefix="aiw-")
        home = Path(self.directory.name).resolve()
        self.sock = home / "writer.sock"
        if len(os.fsencode(self.sock)) >= 108:
            raise WriterError("temporary directory too long for a private socket")
        binary = _unpack(_asset(RUNTIME, home, self.deadline, self.local), home)
        weights = _asset(self.weights, home, self.deadline, self.local)
        args = [
            str(binary),
            "--model",
            str(weights),
            "--host",
            str(self.sock),
            "--alias",
            "qwen35",
            "--threads",
            str(self.threads),
            "--parallel",
            "1",
            "--ctx-size",
            "3072",
            "--poll",
            "0",
            "--cache-ram",
            "0",
            "--no-cache-idle-slots",
            "--no-warmup",
            "--reasoning",
            "off",
            "--no-webui",
            "--no-slots",
            "--offline",
            "--timeout",
            str(self.request_timeout),
        ]
        if self.adapter is not None:
            args += ["--lora", str(self.adapter.resolve())]
        # A crawler may have source credentials. The local subprocess never
        # inherits those, proxy settings, or any token from the CI job.
        env = {
            "PATH": os.defpath,
            "HOME": str(home),
            "TMPDIR": str(home),
            "LD_LIBRARY_PATH": str(binary.parent),
            "LC_ALL": "C.UTF-8",
        }
        ready_by = min(self.deadline, time.monotonic() + 35)
        self.process = subprocess.Popen(
            args,
            cwd=binary.parent,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.starts += 1
        while self.process.poll() is None:
            remaining = _remaining(ready_by)
            try:
                code, _ = self._send("/health", None, min(0.8, remaining))
                if code == 200:
                    self.startup_s = round(time.monotonic() - now, 2)
                    return
            except (OSError, http.client.HTTPException):
                pass
            time.sleep(0.1)
        raise WriterError(f"llama-server failed to start (exit {self.process.returncode})")

    def _send(self, path, payload, timeout):
        conn = _Socket(self.sock, timeout)
        try:
            body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode()
            conn.request(
                "GET" if payload is None else "POST",
                path,
                body,
                headers={"Content-Type": "application/json", "Connection": "close"},
            )
            response = conn.getresponse()
            data = response.read(MAX_RESPONSE + 1)
            if len(data) > MAX_RESPONSE:
                raise WriterError("oversized generation response")
            return response.status, data
        finally:
            conn.close()

    def __call__(self, prompt: list[dict], task: str, attempt: int) -> str:
        if self.closed:
            raise WriterError("writer already stopped")
        try:
            if self.process is None:
                self._start()
            payload = {
                "model": "qwen35",
                "messages": prompt,
                "max_tokens": TOKENS[task],
                "temperature": 0,
                "repeat_penalty": 1.12 if attempt else 1.06,
                "cache_prompt": False,
                "chat_template_kwargs": {"enable_thinking": False},
                "stream": False,
            }
            if self.constrain:
                payload["grammar"] = _grammar(task)
            self.requests += 1
            code, data = self._send(
                "/v1/chat/completions",
                payload,
                min(self.request_timeout, _remaining(self.deadline)),
            )
            _remaining(self.deadline)
            if code != 200:
                raise WriterError(f"llama-server HTTP {code}")
            answer = json.loads(data)
            item = answer["choices"][0]
            self.output_tokens += int(answer["usage"]["completion_tokens"])
            text = item["message"]["content"]
            if item.get("finish_reason") != "stop" or not isinstance(text, str):
                return ""  # A truncated line must never become a publication.
            return text.strip()
        except (
            OSError,
            http.client.HTTPException,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            tarfile.TarError,
            WriterError,
        ) as exc:
            self.close()
            if isinstance(exc, (TimeoutError, WriterError)):
                raise
            raise WriterError(f"writer unavailable: {type(exc).__name__}") from None
