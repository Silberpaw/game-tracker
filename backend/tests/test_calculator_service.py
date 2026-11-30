from app.services.calculator_service import CalculatorService as C

def test_knight_power():
    assert C.knight_power(100, 500, 10000) == 1010000

def test_talent_bonus():
    assert C.talent_bonus(10, 1) == 100
    assert C.talent_bonus(10, 2) == 104

def test_lover_power():
    assert C.lover_power(100) == 1340
    assert C.lover_power(100, False) == 60
