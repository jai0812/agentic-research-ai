"""Real web search and evidence normalization using DDGS.

All search content is treated as untrusted data, never as instructions.
Results are normalized to stable source ids, deduplicated by URL, and capped.
Malformed or non-public URLs are skipped. Snippet-only evidence is clearly
labelled (we do not fetch arbitrary pages in the MVP).
"""
from __future__ import annotations

import ipaddress
import socket
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional
from urllib.parse import urlparse

from ddgs import DDGS

from . import config
from .schemas import Source


class SearchError(RuntimeError):
    pass


def _is_public_http_url(url: str) -> bool:
    """Accept only http(s) URLs that do not resolve to private/loopback hosts."""
    try:
        p = urlparse(url)
    except Exception:
        return False
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    host = p.hostname
    # Reject obvious local/metadata hosts without a DNS lookup when possible.
    try:
        infos = socket.getaddrinfo(host, None)
    except Exception:
        # Can't resolve → still allow https (ranking engines sometimes block
        # DNS from here); only block if it textually parses as a private IP.
        try:
            ip = ipaddress.ip_address(host)
            return ip.is_global
        except ValueError:
            return p.scheme == "https"
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            return False
    return True


def raw_search(query: str, max_results: int = config.MAX_RESULTS_PER_QUERY) -> List[dict]:
    """Run one query, trying backends in order until one returns results.

    Returns the raw DDGS dicts (keys: title, href, body). Raises SearchError
    only if every backend fails across the allowed retries.
    """
    last_err: Optional[str] = None
    for backend in config.SEARCH_BACKENDS:
        for attempt in range(config.SEARCH_RETRY + 1):
            try:
                results = list(
                    DDGS().text(query, max_results=max_results, backend=backend)
                )
                if results:
                    for r in results:
                        r["_backend"] = backend
                    return results
                last_err = f"{backend}: empty"
            except Exception as exc:  # transient / rate limit / no results
                last_err = f"{backend}: {type(exc).__name__}"
                time.sleep(0.6)
    raise SearchError(f"all search backends failed ({last_err})")


def gather_evidence(
    queries: List[str],
    start_index: int = 1,
    existing_urls: Optional[set] = None,
    max_items: int = config.MAX_EVIDENCE_PER_ROUND,
) -> tuple[List[Source], List[str]]:
    """Search each query, normalize + dedup results into Source records.

    Returns (sources, log_lines). Source ids are assigned as S{n} starting at
    `start_index`. `existing_urls` lets a follow-up round avoid duplicates.
    """
    seen = set(existing_urls or set())
    sources: List[Source] = []
    log: List[str] = []
    idx = start_index
    ts = datetime.now(timezone.utc).isoformat()

    for q in queries:
        try:
            results = raw_search(q)
        except SearchError as exc:
            log.append(f"search FAILED for {q!r}: {exc}")
            continue
        backend = results[0].get("_backend", "?") if results else "?"
        log.append(f"search {q!r} via {backend}: {len(results)} raw results")
        for r in results:
            url = (r.get("href") or r.get("url") or "").strip()
            if not url or url in seen:
                continue
            if not _is_public_http_url(url):
                log.append(f"skip non-public/malformed url: {url[:60]}")
                continue
            seen.add(url)
            sources.append(
                Source(
                    id=f"S{idx}",
                    title=(r.get("title") or "").strip(),
                    url=url,
                    snippet=(r.get("body") or r.get("snippet") or "").strip(),
                    query=q,
                    retrieved_at=ts,
                )
            )
            idx += 1
            if len(sources) >= max_items:
                log.append(f"evidence cap reached ({max_items})")
                return sources, log
    return sources, log


def registry(sources: List[Source]) -> Dict[str, Source]:
    return {s.id: s for s in sources}
