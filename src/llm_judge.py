"""
llm_judge.py — Brooks PA LLM gate via CLIProxyAPI.

Adds a final LLM judgement layer after all V9 filters. The detector + filters
do their best with rule-based logic; the LLM reads the recent chart context
and estimates win probability the way a human Brooks trader would.

Usage:
    from llm_judge import judge

    result = judge(
        bars=window[-30:],          # last 30 bars
        plan=plan,                  # TradePlan with side/entry/stop/t1/t2
        ai=ai,                      # AlwaysInSignal
        day_type=cur_day_type,
        model='gpt-5.4-mini',
    )
    if not result.pass_:
        # skip trade
        ...
"""
from __future__ import annotations
import json
import os
import time
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import List, Optional

# Use any OpenAI-compatible endpoint (OpenAI / Azure / CLIProxy / vLLM / etc.).
# Set the following env vars before running with --llm-judge:
#   export LLM_BASE_URL="https://api.openai.com/v1"
#   export LLM_API_KEY="sk-..."
CLIPROXY_URL = (os.environ.get("LLM_BASE_URL")
                or os.environ.get("OPENAI_BASE_URL")
                or "https://api.openai.com/v1")
CLIPROXY_KEY = (os.environ.get("LLM_API_KEY")
                or os.environ.get("OPENAI_API_KEY")
                or "")


@dataclass
class JudgeResult:
    pass_: bool
    p_win: float
    reason: str
    raw: str = ""
    error: Optional[str] = None


SYSTEM_PROMPT = (
    "You are an experienced Al Brooks Price Action trader analysing crypto 15m charts. "
    "A rule-based detector has flagged a possible setup. Your job: read the recent "
    "30 bars + market context, then judge whether this setup actually has positive "
    "expectancy under Brooks principles (trader's equation, always-in direction, "
    "tight TR awareness, climax/exhaustion, two-legged PB, magnet levels). "
    "Reply with JSON only: {\"pass\": true|false, \"p_win\": 0.0-1.0, \"reason\": \"<60 chars\"}. "
    "Default to pass=false unless context strongly supports the setup."
)


def _format_bars(bars) -> str:
    """Compact OHLCV table; one line per bar."""
    lines = []
    for i, b in enumerate(bars):
        lines.append(f"  {i:>2}: o={b.o:.1f} h={b.h:.1f} l={b.l:.1f} c={b.c:.1f}")
    return "\n".join(lines)


def _build_user_prompt(bars, plan, ai, day_type: str) -> str:
    side = plan.side
    entry = plan.entry if hasattr(plan, 'entry') else bars[-1].c
    stop = plan.stop
    t1 = plan.target1
    t2 = plan.target2
    setup = getattr(plan, 'setup_label', None)
    if not setup:
        s_obj = getattr(plan, 'setup', None)
        setup = getattr(s_obj, 'value', str(s_obj)) if s_obj is not None else 'unknown'
    risk_dist = abs(entry - stop)
    reward = abs(t1 - entry)
    rr = reward / risk_dist if risk_dist > 0 else 0
    ai_dir = ai.direction if ai else 'NEUTRAL'
    ai_conf = ai.confidence if ai else 1
    return (
        f"Setup: {setup}\n"
        f"Side: {side}\n"
        f"Entry: {entry:.1f}  Stop: {stop:.1f}  T1: {t1:.1f}  T2: {t2:.1f}\n"
        f"Risk: {risk_dist:.1f}  Reward(T1): {reward:.1f}  R:R = 1:{rr:.2f}\n"
        f"Day type: {day_type}  Always-In: {ai_dir} (conf={ai_conf})\n"
        f"Last {len(bars)} bars (oldest → newest):\n{_format_bars(bars)}\n\n"
        f"Question: would a Brooks PA trader take this {side} {setup} now? "
        f"Reply JSON only."
    )


def _http_post_json(url: str, payload: dict, headers: dict, timeout: int = 30) -> str:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _parse_json_loose(text: str) -> Optional[dict]:
    """Strip markdown fences and try to find a JSON object."""
    if not text:
        return None
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`")
        if t.lower().startswith("json"):
            t = t[4:].strip()
    # find first { ... last }
    start = t.find("{")
    end = t.rfind("}")
    if start < 0 or end < 0 or end <= start:
        return None
    candidate = t[start:end + 1]
    try:
        return json.loads(candidate)
    except Exception:
        return None


def judge(bars, plan, ai, day_type: str = "TR",
          model: str = "gpt-5.4-mini",
          timeout: int = 30,
          retries: int = 2) -> JudgeResult:
    """Call CLIProxy LLM. Return JudgeResult; on failure → pass_=True (don't block)."""
    if len(bars) < 5:
        return JudgeResult(pass_=False, p_win=0.0, reason="too few bars")
    user = _build_user_prompt(bars[-30:], plan, ai, day_type)
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ],
        "max_completion_tokens": 200,
        "temperature": 0.1,
    }
    headers = {
        "Authorization": f"Bearer {CLIPROXY_KEY}",
        "Content-Type": "application/json",
    }
    last_err = None
    for attempt in range(retries + 1):
        try:
            raw = _http_post_json(f"{CLIPROXY_URL}/chat/completions", payload, headers, timeout=timeout)
            d = json.loads(raw)
            content = d.get("choices", [{}])[0].get("message", {}).get("content", "") or ""
            obj = _parse_json_loose(content)
            if not obj:
                last_err = f"unparseable: {content[:120]}"
                continue
            pass_ = bool(obj.get("pass", False))
            p_win = float(obj.get("p_win", 0.5))
            reason = str(obj.get("reason", ""))[:80]
            return JudgeResult(pass_=pass_, p_win=p_win, reason=reason, raw=content)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as e:
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(1.0 * (attempt + 1))
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(0.5)
    # fail-open: don't block trades on LLM error (preserve baseline behaviour)
    return JudgeResult(pass_=True, p_win=0.5, reason="LLM_FAIL", error=last_err)


# Simple file-based cache so repeated runs don't re-call LLM on same (ts, setup, side)
class JudgeCache:
    def __init__(self, path: str):
        self.path = path
        self.data = {}
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            except Exception:
                self.data = {}

    @staticmethod
    def key(ts: int, setup: str, side: str) -> str:
        return f"{ts}|{setup}|{side}"

    def get(self, ts: int, setup: str, side: str) -> Optional[JudgeResult]:
        v = self.data.get(self.key(ts, setup, side))
        if not v:
            return None
        return JudgeResult(pass_=v["pass"], p_win=v["p"], reason=v.get("r", ""), raw=v.get("raw", ""))

    def put(self, ts: int, setup: str, side: str, res: JudgeResult):
        self.data[self.key(ts, setup, side)] = {
            "pass": res.pass_, "p": res.p_win, "r": res.reason, "raw": res.raw[:200],
        }

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False)
        except Exception:
            pass


if __name__ == "__main__":
    # Smoke test
    from dataclasses import dataclass as _dc
    @_dc
    class _Bar:
        ts: int; o: float; h: float; l: float; c: float; v: float
    @_dc
    class _Plan:
        side: str = "LONG"
        entry: float = 100.0
        stop: float = 99.0
        target1: float = 102.0
        target2: float = 104.0
        setup_label: str = "H2 / L2 (PB count)"
    @_dc
    class _AI:
        direction: str = "LONG"
        confidence: int = 4
    bars = [_Bar(i*900, 100, 100.5, 99.5, 100.2, 100) for i in range(30)]
    r = judge(bars, _Plan(), _AI(), day_type="TR")
    print("PASS:", r.pass_, "P:", r.p_win, "R:", r.reason)
