# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
"""Prompt values from a request may fill prompts, never replace document fields."""

import json
from unittest.mock import patch

import frappe

from pdf_forms.api import print_format
from pdf_forms.tests._fixtures import make_form_pdf, make_template
from pdf_forms.tests.utils import FrappeTestCase


class TestPromptData(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.set_user("Administrator")
		cls.tpl = make_template(
			"_Test Prompt Data Template",
			"ToDo",
			make_form_pdf([("F1", "Description", "text", 0, "Helv", 9)], title="prompt data"),
		)
		cls.tpl.append("prompts", {"field_name": "note", "label": "Note"})
		cls.tpl.save(ignore_permissions=True)
		cls.todo = frappe.get_doc({"doctype": "ToDo", "description": "saved description"}).insert()

	@classmethod
	def tearDownClass(cls):
		frappe.set_user("Administrator")
		frappe.delete_doc("ToDo", cls.todo.name, force=1, ignore_permissions=True)
		frappe.delete_doc("Form Template", cls.tpl.name, force=1, ignore_permissions=True)
		super().tearDownClass()

	def test_declared_prompt_is_filled(self):
		data = print_format._print_data(self.tpl.name, self.todo, json.dumps({"note": "typed"}))
		self.assertEqual(data["note"], "typed")

	def test_document_field_is_not_replaced(self):
		data = print_format._print_data(
			self.tpl.name, self.todo, {"description": "forged", "allocated_to": "someone@example.com"}
		)
		self.assertEqual(data["description"], "saved description")
		self.assertNotEqual(data.get("allocated_to"), "someone@example.com")

	def test_download_pdf_prints_the_saved_document(self):
		forged = {"doctype": "ToDo", "name": self.todo.name, "description": "forged"}
		with (
			patch.object(print_format, "_get_form_template_id", return_value=self.tpl.name),
			patch.object(print_format, "build_form_template_pdf", return_value=b"%PDF") as build,
		):
			print_format.download_pdf(
				"ToDo",
				self.todo.name,
				format="any",
				doc=json.dumps(forged),
				prompt_data={"description": "forged", "note": "typed"},
			)
		data = build.call_args.kwargs["data"]
		self.assertEqual(data["description"], "saved description")
		self.assertEqual(data["note"], "typed")
