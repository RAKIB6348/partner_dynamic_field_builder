from odoo import models, fields
from odoo.exceptions import UserError
from lxml import etree
import re

# Supported dynamic field types
SUPPORTED_TYPES = [
    ("char", "Char (Short Text)"),
    ("text", "Text (Long)"),
    ("integer", "Integer"),
    ("float", "Float"),
    ("boolean", "Boolean"),
    ("date", "Date"),
    ("datetime", "DateTime"),
]

class PartnerDynamicFieldBuilder(models.Model):
    _name = "partner.dynamic.field.builder"
    _description = "Partner Dynamic Field Builder"

    field_label = fields.Char(string="Field Label", required=True)
    technical_name = fields.Char(string="Technical Name (optional)", help="Must start with x_. Example: x_passport_no")
    ttype = fields.Selection(SUPPORTED_TYPES, string="Field Type", default="char", required=True)
    add_to_partner_form = fields.Boolean(string="Add to Partner Form", default=True)

    def _sanitize_to_x_name(self, label: str) -> str:
        s = (label or "").strip().lower()
        s = re.sub(r"[^a-z0-9_ ]", "", s)
        s = re.sub(r"\s+", "_", s)
        if not s:
            s = "custom_field"
        if not s.startswith("x_"):
            s = "x_" + s
        return s

    def _get_partner_model(self):
        return self.env["ir.model"]._get("res.partner")

    def _default_value_for_ttype(self, ttype):
        if ttype in ("char", "text"):
            return ""
        if ttype in ("integer", "float"):
            return 0
        if ttype == "boolean":
            return False
        return False

    def _add_field_to_partner_bucket(self, tech):
        bucket_view = self.env.ref(
            "partner_dynamic_field_builder.view_partner_form_dynamic_bucket",
            raise_if_not_found=False
        )
        if not bucket_view:
            return False

        bucket_view = bucket_view.sudo()
        arch = bucket_view.arch_db or ""
        try:
            doc = etree.fromstring(arch.encode("utf-8"))
        except Exception:
            return False

        exists_in_view = doc.xpath(f'.//field[@name="{tech}"]')
        if exists_in_view:
            return True

        groups = doc.xpath('.//group[@name="dynamic_fields_bucket"]')
        if not groups:
            groups = doc.xpath('.//group[@string="Dynamic Fields"]')
        if not groups:
            return False

        groups[0].append(etree.Element("field", name=tech))
        bucket_view.write({"arch_db": etree.tostring(doc, encoding="unicode")})
        return True

    def action_create_field(self):
        self.ensure_one()
        model = self._get_partner_model()

        tech = (self.technical_name or "").strip()
        tech = tech or self._sanitize_to_x_name(self.field_label)

        if not tech.startswith("x_"):
            raise UserError("Technical Name must start with x_ (example: x_passport_no)")

        field_created = False
        exists = self.env["ir.model.fields"].search([
            ("model_id", "=", model.id),
            ("name", "=", tech),
        ], limit=1)
        field_type = exists.ttype if exists else self.ttype
        if not exists:
            self.env["ir.model.fields"].sudo().create({
                "name": tech,
                "field_description": self.field_label,
                "model_id": model.id,
                "ttype": self.ttype,
                "store": True,
                "required": False,
                "readonly": False,
            })
            field_created = True

        partners = self.env["res.partner"].sudo().search([])
        if partners:
            partners.write({tech: self._default_value_for_ttype(field_type)})

        field_added_to_view = False
        if self.add_to_partner_form:
            field_added_to_view = self._add_field_to_partner_bucket(tech)

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Dynamic Field Updated",
                "message": (
                    f"{tech}: created={field_created}, added_to_view={field_added_to_view}. "
                    "Refresh Contacts form."
                ),
                "sticky": False,
            }
        }
