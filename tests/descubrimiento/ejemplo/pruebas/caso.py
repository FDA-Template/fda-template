from .. import calculos as operaciones


def test_centro():
    assert operaciones.centro([2, 4]) == 3
