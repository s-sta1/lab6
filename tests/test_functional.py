import pytest

from src.manager import Manager
from src.models import Parameters, Tenant, Transfer, Bill


def test_total_due_pln_integrity():
    manager = Manager(Parameters())

    for apartment_key in manager.apartments:
        for year in {bill.settlement_year for bill in manager.bills if bill.apartment == apartment_key}:
            for month in {bill.settlement_month for bill in manager.bills if bill.apartment == apartment_key and bill.settlement_year == year}:
                apartment_settlement = manager.get_settlement(apartment_key, year, month)
                tenants_settlements = manager.create_tenants_settlements(apartment_settlement)

                if tenants_settlements == None:
                    continue

                total_tenants_due = sum(ts.total_due_pln for ts in tenants_settlements)

                assert total_tenants_due == pytest.approx(apartment_settlement.total_due_pln), (
                    f"Mieszkanie rok/miesiac {apartment_key} {year}/{month}: "
                    f"suma dla mieszkancow {total_tenants_due} != suma apartament {apartment_settlement.total_due_pln}"
                )





def test_get_debtors():
    manager = Manager(Parameters())
    
    
    with pytest.raises(ValueError):
        manager.get_debtors('apart-polanka', 2025, 13)
    
    
    result = manager.get_debtors('apartment-1', 2025, 1)
    assert result == None
    
    
    result = manager.get_debtors('apart-polanka', 2025, 1)
    assert isinstance(result, list)


def test_get_tax():
    manager = Manager(Parameters())
    
    
    with pytest.raises(ValueError):
        manager.get_tax(2025, 13, 0.085)
    
    
    result = manager.get_tax(2025, 1, 0.085)
    assert isinstance(result, int)
    
    
    total_income = sum(
        t.amount_pln for t in manager.transfers
        if t.settlement_year == 2025 and t.settlement_month == 1
    )
    assert result == round(total_income * 0.085)