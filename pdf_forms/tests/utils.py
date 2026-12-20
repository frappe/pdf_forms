# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt
"""Test base class for every Frappe version this app is tested on.

Frappe v16 and later have IntegrationTestCase, and Frappe develop no longer
has FrappeTestCase. Frappe v15 has only FrappeTestCase.
"""

try:
	from frappe.tests import IntegrationTestCase as FrappeTestCase
except ImportError:
	from frappe.tests.utils import FrappeTestCase

__all__ = ["FrappeTestCase"]
