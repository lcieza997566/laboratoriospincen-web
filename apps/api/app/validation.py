from __future__ import annotations

PROVINCES = [
    "Buenos Aires",
    "Capital Federal",  # CABA
    "Catamarca",
    "Córdoba",
    "Corrientes",
    "Chaco",
    "Chubut",
    "Entre Ríos",
    "Formosa",
    "Jujuy",
    "La Pampa",
    "La Rioja",
    "Mendoza",
    "Misiones",
    "Neuquén",
    "Río Negro",
    "Salta",
    "San Juan",
    "San Luis",
    "Santa Cruz",
    "Santa Fe",
    "Santiago del Estero",
    "Tucumán",
    "Tierra del Fuego",
]

PROVINCE_CODES = {p: i for i, p in enumerate(PROVINCES)}


def validate_province(province: str) -> bool:
    return province in PROVINCES


def validate_postal_code(cp: str, province: str) -> bool:
    """Validación básica de código postal argentino (formato A####AAA o ####)."""
    import re
    cp = cp.strip().replace(" ", "").upper()
    if not cp:
        return True  # opcional
    # Formato CPA: A####AAA (ej: B1886BXE)
    cpa_pattern = r"^[A-Z]\d{4}[A-Z]{3}$"
    # Formato viejo: #### (ej: 1886)
    old_pattern = r"^\d{4}$"
    return bool(re.match(cpa_pattern, cp) or re.match(old_pattern, cp))