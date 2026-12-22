from __future__ import annotations

from typing import Any

from .lang.en import en
from .lang.fa import fa


class Localization:
    def __init__(self) -> None:
        self._langs: dict[str, dict] = {'fa': fa, 'en': en}
        self._locale = 'fa'

    def setLang(self, name: str, trans: dict) -> None:
        self._langs[name] = trans

    def getLocale(self) -> str:
        return self._locale

    def setLocale(self, locale: str) -> None:
        self._locale = locale

    def isLocale(self, locale: str) -> bool:
        return self._locale == locale

    def trans(self, key: str, locale: str | None = None) -> Any:
        """Look up a dotted key; the key itself is returned when it has no translation."""
        result: Any = self._langs.get(locale or self._locale)

        for part in key.split('.'):
            if not isinstance(result, dict) or part not in result:
                return key

            result = result[part]

        return result


localization = Localization()
