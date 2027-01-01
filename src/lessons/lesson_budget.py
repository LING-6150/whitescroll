"""Single-use DeepSeek lesson retries. Never retain the page or accept a client-supplied cap."""
from collections import OrderedDict
from dataclasses import replace
from hashlib import sha256
import json
from threading import Lock

from .. import lesson_diagnostics as diagnostics
from ..settings import output_token_limit


# Only the last 64 truncated requests on this server can be resumed.
_pending = OrderedDict()
_lock = Lock()


class LessonBudget:
    def __init__(self, identity, payload, resume):
        self.key = sha256(json.dumps([identity, payload], sort_keys=True).encode()).digest()
        self.index = payload["index"]
        self.current = None
        self.counts = {}
        self.retry_limit = None
        self.cap = output_token_limit("deepseek", lesson_index=self.index)
        if resume:
            with _lock:
                if resume in _pending and _pending[resume][0] == self.key:
                    _, self.counts, self.retry_limit = _pending.pop(resume)

    def for_call(self, remote, request):
        # The same page can make several different review calls. A length
        # stop on one must not change the draft or a different review.
        self.current = (diagnostics.begin_call(), request.get("verification_tool"),
                        request.get("verification_component"), bool(request.get("visual_tools")),
                        bool(request.get("json_object")))
        model = replace(remote, truncations=self.counts.get(self.current, 0))
        self.cap = model.output_limit
        return model

    def paused(self, entry):
        if self.current is None:
            # A busy server has not made a call. Carry the existing allowance
            # to the new diagnostic without counting another truncation.
            if entry.get("category") != "busy" or self.retry_limit is None:
                return
            limit = self.retry_limit
        elif entry.get("finishReason") in ("length", "max_tokens"):
            count = self.counts.get(self.current, 0)
            limit = output_token_limit("deepseek", lesson_index=self.index, truncations=count + 1)
            if limit > self.cap:
                self.counts[self.current] = count + 1
        else:
            return
        entry["resumeOutputTokenCap"] = limit
        with _lock:
            _pending[entry["id"]] = self.key, self.counts.copy(), limit
            if len(_pending) > 64:
                _pending.popitem(last=False)
