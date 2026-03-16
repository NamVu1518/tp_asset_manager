from odoo import fields, models, api

class TpPositions(models.Model):
    _name = 'tp.positions'
    _description = 'Positions'

    name = fields.Char()
    borrower_ids = fields.One2many(
        'tp.asset.borrower',
        'pos_id',
        string='Borrower',
    )
