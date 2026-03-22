import re
from dataclasses import dataclass
from typing import Optional

from bot.categories import guess_category


@dataclass
class ParsedTransaction:
    type: str  # "gasto" o "ingreso"
    amount: float
    description: str
    category: str


def _normalize_amount(raw: str) -> float:
    """Convierte formatos como 1.500.000 o 1,500,000 o 15000 a float."""
    # Si tiene puntos como separadores de miles (ej: 1.500.000)
    if re.match(r"^\d{1,3}(\.\d{3})+$", raw):
        return float(raw.replace(".", ""))
    # Si tiene comas como separadores de miles (ej: 1,500,000)
    if re.match(r"^\d{1,3}(,\d{3})+$", raw):
        return float(raw.replace(",", ""))
    # Numero simple
    cleaned = raw.replace(".", "").replace(",", "")
    return float(cleaned)


def parse(text: str) -> Optional[ParsedTransaction]:
    """Parsea un mensaje de texto y retorna una transaccion estructurada."""
    text = text.strip()
    if not text:
        return None

    text_lower = text.lower()

    # Determinar tipo
    tx_type = "gasto"
    if text_lower.startswith("ingreso"):
        tx_type = "ingreso"
        text = text[7:].strip()
        text_lower = text.lower()

    # Buscar el monto: un numero con posibles separadores de miles
    amount_pattern = r"\b(\d{1,3}(?:[.,]\d{3})*|\d+)\b"
    matches = re.findall(amount_pattern, text)

    if not matches:
        return None

    # Tomar el numero mas grande como el monto (heuristica simple)
    best_amount = 0.0
    best_match = ""
    for m in matches:
        try:
            val = _normalize_amount(m)
            if val > best_amount:
                best_amount = val
                best_match = m
        except ValueError:
            continue

    if best_amount <= 0:
        return None

    # La descripcion es todo excepto el monto
    description = text.replace(best_match, "").strip()
    description = re.sub(r"\s+", " ", description)

    if not description:
        description = "sin descripcion"

    category = guess_category(description)
    if tx_type == "ingreso" and category == "otros":
        category = "ingresos"

    return ParsedTransaction(
        type=tx_type,
        amount=best_amount,
        description=description,
        category=category,
    )
