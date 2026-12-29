from src.generation.generate_companies import generate_companies
from src.generation.generate_vendors import generate_vendors
from src.generation.export_csv import export_to_csv


def main():
    companies = generate_companies(5)

    companies[0]["bank_account_ref"] = "ACC-111111"  # DR001
    companies[1]["bank_account_ref"] = "ACC-222222"  # DR002
    companies[2]["bank_account_ref"] = "ACC-222222"  # DR002

    vendors = generate_vendors(companies, tenant_id=3)

    export_to_csv(
        companies,
        "data/synthetic/companies.csv"
    )

    export_to_csv(
        vendors,
        "data/synthetic/vendors.csv"
    )

    print(f"Exported {len(companies)} companies")
    print(f"Exported {len(vendors)} vendors")

if __name__ == "__main__":
    main()