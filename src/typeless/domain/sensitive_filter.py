"""Detección local de patrones sensibles sin conservar coincidencias."""

import re


class SensitiveContentFilter:
    def __init__(self) -> None:
        self._patterns = (
            ("clave privada", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")),
            (
                "credencial asignada",
                re.compile(
                    r'''(?ix)(?<![\w])(?:password|passwd|pwd|contrase[nñ]a|'''
                    r'''api[_-]?key|access[_-]?token|auth[_-]?token|secret)'''
                    r'''[\s"']*[:=]\s*["']?[^\s"'`,;}{\]\)]+'''
                ),
            ),
            (
                "token de acceso",
                re.compile(
                    r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|"
                    r"github_pat_[A-Za-z0-9_]{20,}|"
                    r"AKIA[0-9A-Z]{16}|"
                    r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)\b"
                ),
            ),
            (
                "correo electrónico",
                re.compile(r"\b[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\b"),
            ),
        )

    def inspect(self, text: str) -> tuple[str, ...]:
        return tuple(category for category, pattern in self._patterns if pattern.search(text))
