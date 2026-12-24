from __future__ import annotations

from .settings import Settings


class ArbovirusService:
    def __init__(self, s: Settings):
        self.settings = s
        self._cache = None
        self._cache_ts = 0.0

    def get(self, force: bool = False) -> dict:
        import time

        now = time.time()
        if not force and self._cache is not None and (now - self._cache_ts) < 300:
            return self._cache

        # Placeholder: integrar con Boletín Epidemiológico Nacional (MSAL Argentina)
        data = {
            "source": "Boletín Epidemiológico Nacional - Ministerio de Salud (datos públicos)",
            "dengue_cases_2026": "consultar https://www.argentina.gob.ar/salud/boletin-epidemiologico",
            "aedes_aegypti_risk_zones": ["CABA", "GBA", "Buenos Aires", "Córdoba", "Santa Fe", "Entre Ríos"],
            "last_updated": now,
        }
        self._cache = data
        self._cache_ts = now
        return data