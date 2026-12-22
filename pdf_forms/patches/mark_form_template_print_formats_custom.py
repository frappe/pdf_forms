import frappe

from pdf_forms.utils.print_format import PLACEHOLDER_HTML


def execute():
	"""Mark print formats of older form templates as custom formats.

	Templates made before custom_format was set on create have a plain print
	format. Newer Frappe sends those to /printpreview, which looks for a Jinja
	file on disk and fails with "No template found at path".
	"""
	formats = frappe.get_all(
		"Print Format",
		filters={"form_template": ["is", "set"], "custom_format": 0},
		fields=["name", "html", "doc_type"],
	)
	for print_format in formats:
		frappe.db.set_value(
			"Print Format",
			print_format.name,
			{"custom_format": 1, "html": print_format.html or PLACEHOLDER_HTML},
			update_modified=False,
		)
		frappe.clear_cache(doctype=print_format.doc_type)
