# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Compatibility helpers for the Frappe versions this app runs on (v15 and v16).

- frappe_download_pdf_kwargs: keep only the arguments that the installed
  frappe.utils.print_format.download_pdf accepts (v15 has no pdf_generator).
- get_print_document: load the document for the print view with a read
  permission check because v15 ignores check_permission on get_doc.
"""

import inspect

import frappe
from frappe.utils.print_format import download_pdf as frappe_download_pdf


def frappe_download_pdf_kwargs(**kwargs) -> dict:
	accepted = inspect.signature(frappe_download_pdf).parameters
	return {key: value for key, value in kwargs.items() if key in accepted}


def get_print_document(doc: str | dict, name: str | None = None):
	if isinstance(name, str):
		document = frappe.get_doc(doc, name)
	else:
		document = frappe.get_doc(frappe.parse_json(doc))
	document.check_permission("read")
	return document
