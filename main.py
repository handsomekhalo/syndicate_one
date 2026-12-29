from src.pipeline.extract import extract_csv
from src.pipeline.transform import (
    clean_employee,
    convert_employee_types,
    get_missing_fields,
    has_required_fields,
    transform_employees,
)
from src.pipeline.load import load_employees
from src.pipeline.load_companies import load_companies
from src.pipeline.load_vendors import load_vendors


def main():
    # 1. Load companies
    companies = extract_csv("data/synthetic/companies.csv")
    inserted_companies = load_companies(companies)
    print("Companies inserted:", inserted_companies)

    # 2. Load vendors
    vendors = extract_csv("data/synthetic/vendors.csv")
    inserted_vendors = load_vendors(vendors, tenant_id=3)
    print("Vendors inserted:", inserted_vendors)

    # 3. Extract, transform, and load employees
    employees = extract_csv("data/synthetic/employees.csv")
    valid_employees, rejected_employees = transform_employees(employees)
    inserted_employees = load_employees(
        valid_employees,
        tenant_id=3  # Trusted test tenant for now
    )

    print("Employees extracted:", len(employees))
    print("Employees valid:", len(valid_employees))
    print("Employees rejected:", len(rejected_employees))
    print("Employees inserted:", inserted_employees)


if __name__ == "__main__":
    main()