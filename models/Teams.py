from odoo import fields, models, api

class TpTeams(models.Model):
    _name = 'tp.teams'
    _description = 'Teams'

    name = fields.Char(string='Team')
    leader_id = fields.Many2one(
        "tp.asset.borrower",
        string = 'Leader',
    )

    borrower_ids = fields.One2many(
        "tp.asset.borrower",
        'team_id',
        string = 'Borrower',
    )