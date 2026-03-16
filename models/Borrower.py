from odoo import fields, models, api

class TpBorrower(models.Model):
    _name = 'tp.asset.borrower'
    _description = 'Asset Borrower'

    name = fields.Char(string='Name')
    email = fields.Char(
        string='Email',
        default='@tp.com.vn',
    )

    is_active = fields.Boolean(
        string='Is Active',
        default=True,
    )

    teams_ids = fields.One2many(
        "tp.teams",
        "leader_id",
        string='Teams',
    )

    team_id = fields.Many2one(
        'tp.teams',
        string='Team',
    )

    pos_id = fields.Many2one(
        'tp.positions',
        string='Position',
    )

    asset_ids = fields.One2many(
        'tp.asset',
        'borrower_id',
        string = 'Asset',
    )

    request_ids = fields.One2many(
        "tp.asset.borrow.requests",
        "borrower_id",
        string = "History",
        domain=[('request_state', '=', 'his')]
    )





class TpBorrowerDocument(models.Model):
    _inherit = 'tp.asset.borrower'

    doc_ids = fields.One2many(
        'tp.document',
        'borrower_id',
        string = 'Document',
    )

    def action_open_handover_wizard(self):
        lines = []
        for asset in self.asset_ids:
            lines.append((0, 0, {
                'asset_id': asset.id,
                'note': '',
            }))

        receiver_id = self
        settings = self.env['tp.system.settings'].search([], limit=1)
        sender_id = settings.default_sender_id if settings else False

        return {
            'name': 'Handover Report',
            'type': 'ir.actions.act_window',
            'res_model': 'tp.asset.borrower.reports.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_line_ids': lines,
                'default_receiver_id': receiver_id.id,
                'default_sender_id': sender_id.id if sender_id else False,
            }
        }

    def action_open_retrieval_wizard(self):
        lines = []
        for asset in self.asset_ids:
            lines.append((0, 0, {
                'asset_id': asset.id,
                'note': '',
            }))

        receiver_id = self
        settings = self.env['tp.system.settings'].search([], limit=1)
        sender_id = settings.default_sender_id if settings else False

        return {
            'name': 'Handover Report',
            'type': 'ir.actions.act_window',
            'res_model': 'tp.asset.borrower.reports.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_line_ids': lines,
                'default_receiver_id': receiver_id.id,
                'default_sender_id': sender_id.id if sender_id else False,
            }
        }

    def action_view_all_documents(self):
        self.ensure_one()
        return {
            'name': 'All Documents',
            'type': 'ir.actions.act_window',
            'res_model': 'tp.document',
            'view_mode': 'kanban,list,form',
            'domain': [('id', 'in', self.doc_ids.ids)],
            'target': 'current',
            'context': {'default_borrower_id': self.id},
        }