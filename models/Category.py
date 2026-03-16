from odoo import fields, models, api
from . import Config

class TpCategory(models.Model):
    _name = 'tp.category'
    _description = 'Asset Management'

    name = fields.Char(string="Category Name")
    category_name = fields.Char(
        string="Category Name",
        compute="_compute_category_name",
        recursive=True
    )
    prefix_code = fields.Selection(
        selection = Config.PREFIX_CODE,
        string = "Prefix Code"
    )

    parent_id = fields.Many2one(
        "tp.category",
        string = "Parent Category",
        ondelete = "restrict"
    )

    child_ids = fields.One2many(
        "tp.category",
        "parent_id",
        string="Child Categories"
    )

    asset_ids = fields.One2many(
        "tp.asset",
        "category_id",
        string="Asset"
    )

    @api.depends("name", "parent_id", "parent_id.category_name")
    def _compute_category_name(self):
        for record in self:
            if record.parent_id:
                record.category_name = (
                    record.parent_id.category_name + " \\ " + record.name
                )
            else:
                record.category_name = record.name





