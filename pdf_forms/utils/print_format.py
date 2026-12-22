import frappe

PLACEHOLDER_HTML = (
	"<!-- Rendered by PDF Forms from the uploaded PDF template. -->"
	'<div class="text-muted">This print format is generated from a PDF form template.</div>'
)


def keep_custom_format(doc, method=None):
	"""Keep the print format of a form template a custom format.

	Frappe renders a format that is not custom with its own Jinja or builder
	pipeline, which cannot draw a PDF form. On newer Frappe the print page
	then fails with "No template found at path".
	"""
	if not doc.get("form_template"):
		return
	doc.custom_format = 1
	doc.html = doc.html or PLACEHOLDER_HTML
