# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
"""The compat helpers must give the same result on Frappe v15 and v16."""

import inspect

import frappe
from frappe.utils.print_format import download_pdf as frappe_download_pdf

from pdf_forms.tests.utils import FrappeTestCase
from pdf_forms.utils.compat import frappe_download_pdf_kwargs, get_print_document

RESTRICTED = "pdf-forms-compat-restricted@example.com"


class TestDownloadPdfKwargs(FrappeTestCase):
	def test_keeps_accepted_arguments(self):
		kwargs = frappe_download_pdf_kwargs(doctype="ToDo", name="x", format="Standard")
		self.assertEqual(kwargs, {"doctype": "ToDo", "name": "x", "format": "Standard"})

	def test_drops_unknown_arguments(self):
		kwargs = frappe_download_pdf_kwargs(doctype="ToDo", name="x", not_an_argument=1)
		self.assertNotIn("not_an_argument", kwargs)

	def test_pdf_generator_follows_installed_frappe(self):
		accepted = "pdf_generator" in inspect.signature(frappe_download_pdf).parameters
		kwargs = frappe_download_pdf_kwargs(doctype="ToDo", name="x", pdf_generator="wkhtmltopdf")
		self.assertEqual("pdf_generator" in kwargs, accepted)


class TestGetPrintDocument(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.set_user("Administrator")
		if not frappe.db.exists("User", RESTRICTED):
			frappe.get_doc(
				{
					"doctype": "User",
					"email": RESTRICTED,
					"first_name": "Restricted",
					"send_welcome_email": 0,
					"roles": [{"role": "Blogger"}],
				}
			).insert(ignore_permissions=True)
		cls.todo = frappe.get_doc({"doctype": "ToDo", "description": "pdf_forms compat"}).insert()

	@classmethod
	def tearDownClass(cls):
		frappe.set_user("Administrator")
		frappe.delete_doc("ToDo", cls.todo.name, force=1, ignore_permissions=True)
		frappe.delete_doc("User", RESTRICTED, force=1, ignore_permissions=True)
		super().tearDownClass()

	def tearDown(self):
		frappe.set_user("Administrator")

	def test_loads_by_name(self):
		document = get_print_document("ToDo", self.todo.name)
		self.assertEqual(document.name, self.todo.name)

	def test_loads_from_dict(self):
		document = get_print_document(self.todo.as_dict())
		self.assertEqual(document.name, self.todo.name)

	def test_by_name_checks_read_permission(self):
		frappe.set_user(RESTRICTED)
		with self.assertRaises(frappe.PermissionError):
			get_print_document("ToDo", self.todo.name)

	def test_from_dict_checks_read_permission(self):
		frappe.set_user(RESTRICTED)
		with self.assertRaises(frappe.PermissionError):
			get_print_document(self.todo.as_dict())

	def test_from_json_checks_read_permission(self):
		frappe.set_user(RESTRICTED)
		with self.assertRaises(frappe.PermissionError):
			get_print_document(self.todo.as_json())
