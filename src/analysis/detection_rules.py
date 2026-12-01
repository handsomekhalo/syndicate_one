

from src.database.connection import get_db_connection


def detect_shared_bank_accounts(tenant_id):
    query = """
        SELECT
            e.employee_id AS employee_id,
            c.company_id AS company_id,
            v.vendor_id AS vendor_id,
            TRIM(e.bank_account_ref) AS bank_account_ref
        FROM employees e
        JOIN companies c
            ON TRIM(e.bank_account_ref) = TRIM(c.bank_account_ref)
        JOIN vendors v
            ON c.company_id = v.company_id
        WHERE e.tenant_id = %(tenant_id)s
          AND v.tenant_id = %(tenant_id)s
          AND e.bank_account_ref IS NOT NULL
          AND TRIM(e.bank_account_ref) <> ''
          AND c.bank_account_ref IS NOT NULL
          AND TRIM(c.bank_account_ref) <> ''
    """
    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, {"tenant_id": tenant_id})
            rows = cursor.fetchall()

    findings = []
    for row in rows:
        employee_id, company_id, vendor_id, bank_account_ref = row
        findings.append({
            "rule_code": "DR001",
            "employee_id": employee_id,
            "company_id": company_id,
            "vendor_id": vendor_id,
            "bank_account_ref": bank_account_ref,
            "reason": (
                f"Employee {employee_id}'s bank account reference ({bank_account_ref}) "
                f"matches company {company_id}, which is linked to vendor {vendor_id}."
            ),
        })

    return findings
            

def detect_shared_company_bank_accounts(tenant_id):
    query = """
        SELECT
            TRIM(c.bank_account_ref) AS normalized_bank_ref,
            COUNT(*) AS companies_count,
            STRING_AGG(c.company_id, ', ' ORDER BY c.company_id) AS company_ids,
            STRING_AGG(v.vendor_id, ', ' ORDER BY c.company_id) AS vendor_ids
        FROM companies c
        JOIN vendors v
            ON c.company_id = v.company_id
        WHERE c.bank_account_ref IS NOT NULL
          AND TRIM(c.bank_account_ref) <> ''
          AND v.tenant_id = %(tenant_id)s
        GROUP BY normalized_bank_ref
        HAVING COUNT(*) > 1;
    """

    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, {"tenant_id": tenant_id})
            rows = cursor.fetchall()

    findings = []
    for row in rows:
        normalized_bank_ref, companies_count, company_ids, vendor_ids = row
        findings.append({
            "rule_code": "DR002",
            "bank_account_ref": normalized_bank_ref,
            "companies_count": companies_count,
            "company_ids": company_ids,
            "vendor_ids": vendor_ids,
            "reason": (
                f"{companies_count} companies ({company_ids}) share bank account "
                f"reference {normalized_bank_ref} and are linked to vendors {vendor_ids}."
            ),
        })

    return findings
# def detect_shared_company_bank_accounts(tenant_id):
#     query = """
#         -- Rule 002 query 
#         SELECT
#             LOWER(TRIM(c.bank_account_ref)) AS normalized_bank_ref,
#             COUNT(*) AS companies_count,
#             --STRING_AGG(c.company_id, ', ' ORDER BY c.company_id) AS company_ids,
#            -- STRING_AGG(c.company_id ORDER BY c.company_id) AS company_ids,
#             --STRING_AGG(v.vendor_id ORDER BY c.company_id ) AS  vendor_ids
#             STRING_AGG(c.company_id::text, ', ' ORDER BY c.company_id) AS company_ids,
#             STRING_AGG(v.vendor_id::text, ', ' ORDER BY c.company_id) AS vendor_ids
#         FROM companies c
#             JOIN vendors v
#             ON c.company_id = v.company_id
#             WHERE c.bank_account_ref IS NOT NULL
#             AND TRIM(c.bank_account_ref) <> ''
#             AND v.tenant_id = %(tenant_id)s
#             GROUP BY normalized_bank_ref
#             HAVING COUNT(*) > 1;
#         """
    
#     with get_db_connection() as connection:
#         with connection.cursor() as cursor:
#             cursor.execute(query, {"tenant_id": tenant_id})
#             rows = cursor.fetchall()

#     findings = []
#     for row in rows:
#         normalized_bank_ref, companies_count, company_ids, vendor_ids = row
#         findings.append({
#             "rule_code": "DR002",
#             "normalized_bank_ref": normalized_bank_ref,
#             "companies_count": companies_count,
#             "company_ids": company_ids,
#             "vendor_ids": vendor_ids,
#             "reason": (
#                 f"Bank ref {normalized_bank_ref}'and company count ({companies_count}) "
#                 f"matching company {company_ids},s which is linked to vendors {vendor_ids}."
#             ),
#         })

#     return findings


if __name__ == "__main__":
    dr001_findings = detect_shared_bank_accounts(tenant_id=3)
    dr002_findings = detect_shared_company_bank_accounts(tenant_id=3)

    print("DR001 results:")
    for finding in dr001_findings:
        print(finding)

    print("DR002 results:")
    for finding in dr002_findings:
        print(finding)

        


    






















 # 
 # 
 # 
 # 
 # 
 # 
 # 
 # 
 # 
 # 
 # 
 # 
 # 
 
 
 
 
  #SELECT
    #LOWER(TRIM(bank_account_ref)) AS normalized_bank_ref,
    #COUNT(*) AS companies_count,
   # STRING_AGG(company_id, ', ' ORDER BY company_id) AS company_ids
   # FROM companies
   # WHERE bank_account_ref IS NOT NULL
   # AND (TRIM(bank_account_ref)) <> ''
   # GROUP BY normalized_bank_ref
   # HAVING COUNT(*) > 1;


# BEGIN;

# INSERT INTO companies (company_id, company_name, registration_number, is_active, bank_account_ref)
# VALUES ('COMP-TEST-1', 'Test Company', 'REG-TEST-1', true, 'ACC-642984');

# SELECT

#     LOWER(TRIM(c.bank_account_ref)) AS normalized_bank_ref,

#     COUNT(*) AS companies_count,
#     STRING_AGG(c.company_id, ', ' ORDER BY c.company_id) AS company_ids,
#     STRING_AGG(c.vendor_id, ', ' ) AS  vendor_id


# FROM companies c
#  JOIN vendors v
#     ON c.company_id = v.company_id

# WHERE c.bank_account_ref IS NOT NULL
#   AND TRIM(c.bank_account_ref) <> ''

# AND v.tenant_id = 3

# GROUP BY normalized_bank_ref
# HAVING COUNT(*) > 1;

# ROLLBACK;