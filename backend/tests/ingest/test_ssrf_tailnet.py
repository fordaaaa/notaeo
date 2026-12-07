"""SSRF regression: Tailscale CGNAT (100.64.0.0/10) is not `is_private`."""
from __future__ import annotations

import socket

import pytest

from core.fetcher import FetchError, _validate_url


def _resolver(*addresses: str):
    def fake(*args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 443)) for address in addresses]

    return fake


@pytest.mark.parametrize(
    "address",
    ["100.64.0.1", "100.100.100.100", "100.127.255.254", "::ffff:100.64.0.1"],
)
def test_rejects_tailnet_cgnat_addresses(monkeypatch: pytest.MonkeyPatch, address: str) -> None:
    monkeypatch.setattr(socket, "getaddrinfo", _resolver(address))
    with pytest.raises(FetchError):
        _validate_url("https://peer.tailnet.ts.net/article")


@pytest.mark.parametrize("address", ["10.0.0.5", "127.0.0.1", "169.254.1.1", "192.168.1.1", "0.0.0.0", "224.0.0.1"])
def test_rejects_other_non_public_addresses(monkeypatch: pytest.MonkeyPatch, address: str) -> None:
    monkeypatch.setattr(socket, "getaddrinfo", _resolver(address))
    with pytest.raises(FetchError):
        _validate_url("https://example.com/article")


def test_allows_a_public_address(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(socket, "getaddrinfo", _resolver("93.184.216.34"))
    _validate_url("https://example.com/article")


def test_rejects_when_any_resolved_address_is_non_public(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = {"n": 0}

    def fake(*args, **kwargs):
        calls["n"] += 1
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("100.64.0.7", 443)),
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake)
    with pytest.raises(FetchError):
        _validate_url("https://rebind.example/article")
