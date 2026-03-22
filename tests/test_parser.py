import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot.parser import parse


def test_gasto_simple():
    result = parse("almuerzo 15000")
    assert result is not None
    assert result.type == "gasto"
    assert result.amount == 15000
    assert result.description == "almuerzo"
    assert result.category == "alimentacion"


def test_ingreso():
    result = parse("ingreso salario 3500000")
    assert result is not None
    assert result.type == "ingreso"
    assert result.amount == 3500000
    assert result.description == "salario"
    assert result.category == "ingresos"


def test_monto_con_puntos():
    result = parse("mercado 1.500.000")
    assert result is not None
    assert result.amount == 1500000


def test_monto_primero():
    result = parse("15000 almuerzo")
    assert result is not None
    assert result.amount == 15000
    assert result.description == "almuerzo"


def test_transporte():
    result = parse("taxi 8000")
    assert result is not None
    assert result.type == "gasto"
    assert result.amount == 8000
    assert result.category == "transporte"


def test_sin_monto():
    result = parse("almuerzo")
    assert result is None


def test_vacio():
    result = parse("")
    assert result is None


def test_sin_descripcion():
    result = parse("15000")
    assert result is not None
    assert result.description == "sin descripcion"


def test_ingreso_sin_categoria_especifica():
    result = parse("ingreso 500000")
    assert result is not None
    assert result.type == "ingreso"
    assert result.category == "ingresos"


def test_multiples_palabras():
    result = parse("cena con amigos 45000")
    assert result is not None
    assert result.amount == 45000
    assert "cena con amigos" in result.description
