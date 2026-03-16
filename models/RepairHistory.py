from odoo import fields, models, api

class TpAssetRepairHistory(models.Model):
    _name = 'tp.asset.repair.history'
    _description = 'Repair History'

    name = fields.Char(string="Content")
    repair_date = fields.Date(string="Repair Date")
    cost = fields.Float(string="Cost")

    asset_id = fields.Many2one(
        'tp.asset',
        string = "Asset Code",
        ondelete = 'cascade',
    )