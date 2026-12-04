import unittest
from uuid import uuid4

# from src.analysis import detect_shared_bank_accounts
from src.analysis.detection_rules import detect_shared_bank_accounts,detect_shared_company_bank_accounts
from src.pipeline.load import load_employees
from src.database.connection import get_db_connection


class TestEmployeeLoading(unittest.TestCase):

    def test_load_prevents_duplicates(self):
        tenant_id = 999999
        employee_id = f"TEST-{uuid4().hex}"

        employee = {
            "employer_id": "TEST-COMPANY",
            "employee_id": employee_id,
            "person_id": "TEST-PERSON",
            "first_name": "Thabo",
            "last_name": "Mokoena",
            "sa_id_number": None,
            "bank_account_ref": None,
            "city": "Johannesburg",
            "phone_number": None,
            "is_active": True,
        }

        try:
            first_insert = load_employees([employee], tenant_id)
            second_insert = load_employees([employee], tenant_id)

            self.assertEqual(first_insert, 1)
            self.assertEqual(second_insert, 0)

        finally:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        DELETE FROM employees
                        WHERE tenant_id = %s
                          AND employer_id = %s
                          AND employee_id = %s

            
                        """,
                        (tenant_id, "TEST-COMPANY", employee_id),
                    )

    def test_detection_respects_tenant_isolation(self):
        tenant_a = 999999
        tenant_b = 999998
        suffix = uuid4().hex
        bank_ref = f"TEST-ACC-{suffix}"
        company_id = f"TEST-COMP-{suffix}"
        employee_id = f"TEST-EMP-{suffix}"
        vendor_id = f"TEST-VEN-{suffix}"
        registration_number = f"TEST-REGIST-{suffix}"
        is_active = True
        first_name = f"FIRST-NAME-{suffix}"
        last_name = f"LAST-NAME-{suffix}"
        vendor_status=True

        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO companies (company_id, company_name, bank_account_ref, registration_number,is_active)
                        VALUES (%(company_id)s, %(company_name)s, %(bank_ref)s,%(registration_number)s,%(is_active)s)

                        """,
                        {"company_id": company_id,"company_name": f"TEST-COMPANY-{suffix}","bank_ref": bank_ref,
                         "registration_number": registration_number,"is_active":is_active
    },
                        
                    )
                    cursor.execute(
                        """
                        INSERT INTO employees (tenant_id, employer_id, employee_id, bank_account_ref,first_name,last_name,is_active)
                        VALUES (%(tenant)s, 'TEST-COMPANY', %(employee_id)s, %(bank_ref)s, %(first_name)s,%(last_name)s,%(is_active)s)
                        """,
                        {"tenant": tenant_a, "employee_id": employee_id, "bank_ref": bank_ref, "first_name": first_name,"last_name":last_name,"is_active":is_active},
                    )
                    cursor.execute(
                        """
                        INSERT INTO vendors (tenant_id, vendor_id, company_id, vendor_status)
                        VALUES (%(tenant)s, %(vendor_id)s, %(company_id)s, %(vendor_status)s)
                        """,
                        {"tenant": tenant_a, "vendor_id": vendor_id, "company_id": company_id,"vendor_status": vendor_status},
                    )

            # Connection block has exited, so the inserts are committed.
            findings_a = detect_shared_bank_accounts(tenant_a)
            findings_b = detect_shared_bank_accounts(tenant_b)

            self.assertEqual(len(findings_a), 1)
            self.assertEqual(findings_b, [])


        finally:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        DELETE FROM vendors
                        WHERE tenant_id = %s AND vendor_id = %s AND company_id = %s
                        """,
                        (tenant_a, vendor_id, company_id),
                    )
                    cursor.execute(
                        "DELETE FROM companies WHERE company_id = %s",
                        (company_id,),
                    )
                    cursor.execute(
                        """
                        DELETE FROM employees
                        WHERE tenant_id = %s AND employee_id = %s
                        """,
                        (tenant_a, employee_id),
                    )
    
    def _insert_company(self, cursor, company_id, company_name, registration_number, bank_ref):
        cursor.execute(
            """
            INSERT INTO companies
                (company_id, company_name, registration_number, is_active, bank_account_ref)
            VALUES
                (%(company_id)s, %(company_name)s, %(registration_number)s, true, %(bank_ref)s)
            """,
            {
                "company_id": company_id,
                "company_name": company_name,
                "registration_number": registration_number,
                "bank_ref": bank_ref,
            },
        )

    def _insert_vendor(self, cursor, tenant_id, vendor_id, company_id):
        cursor.execute(
            """
            INSERT INTO vendors (tenant_id, vendor_id, company_id, vendor_status)
            VALUES (%(tenant_id)s, %(vendor_id)s, %(company_id)s, 'active')
            """,
            {"tenant_id": tenant_id, "vendor_id": vendor_id, "company_id": company_id},
        )

    def _cleanup_dr002(self, tenant_id, vendor_ids, company_ids):
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                for vendor_id in vendor_ids:
                    cursor.execute(
                        "DELETE FROM vendors WHERE tenant_id = %s AND vendor_id = %s",
                        (tenant_id, vendor_id),
                    )
                for company_id in company_ids:
                    cursor.execute(
                        "DELETE FROM companies WHERE company_id = %s",
                        (company_id,),
                    )

    def test_dr002_finds_shared_bank_ref_and_respects_tenant(self):
        tenant_a = 999999
        tenant_b = 999998
        suffix = uuid4().hex
        bank_ref = f"TEST-ACC-{suffix}"
        company_1 = f"COMP-ONE-{suffix}"
        company_2 = f"COMP-TWO-{suffix}"
        vendor_1 = f"TEST-VEN1-{suffix}"
        vendor_2 = f"TEST-VEN2-{suffix}"

        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    self._insert_company(cursor, company_1, f"TEST-COMPANY1-{suffix}", f"TEST-REG-1-{suffix}", bank_ref)
                    self._insert_company(cursor, company_2, f"TEST-COMPANY2-{suffix}", f"TEST-REG-2-{suffix}", bank_ref)
                    self._insert_vendor(cursor, tenant_a, vendor_1, company_1)
                    self._insert_vendor(cursor, tenant_a, vendor_2, company_2)

            # Connection block has exited, so the inserts are committed.
            findings_a = detect_shared_company_bank_accounts(tenant_a)
            findings_b = detect_shared_company_bank_accounts(tenant_b)

            self.assertEqual(len(findings_a), 1)
            finding = findings_a[0]
            self.assertEqual(finding["rule_code"], "DR002")
            self.assertEqual(finding["companies_count"], 2)
            self.assertIn(company_1, finding["company_ids"])
            self.assertIn(company_2, finding["company_ids"])
            self.assertEqual(findings_b, [])

        finally:
            self._cleanup_dr002(tenant_a, [vendor_1, vendor_2], [company_1, company_2])

    def test_dr002_ignores_shared_bank_ref_when_only_one_company_is_vendor(self):
        tenant_a = 999999
        suffix = uuid4().hex
        bank_ref = f"TEST-ACC-{suffix}"
        company_1 = f"COMP-ONE-{suffix}"
        company_2 = f"COMP-TWO-{suffix}"
        vendor_1 = f"TEST-VEN1-{suffix}"

        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    self._insert_company(cursor, company_1, f"TEST-COMPANY1-{suffix}", f"TEST-REG-1-{suffix}", bank_ref)
                    self._insert_company(cursor, company_2, f"TEST-COMPANY2-{suffix}", f"TEST-REG-2-{suffix}", bank_ref)
                    self._insert_vendor(cursor, tenant_a, vendor_1, company_1)

            self.assertEqual(detect_shared_company_bank_accounts(tenant_a), [])

        finally:
            self._cleanup_dr002(tenant_a, [vendor_1], [company_1, company_2])


    if __name__ == "__main__":
        unittest.main()