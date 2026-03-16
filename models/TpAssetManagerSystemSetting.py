from odoo import fields, models, api
from odoo.exceptions import UserError

class TpAssetManagerSystemSettings(models.Model):
    _name = 'tp.system.settings'
    _description = 'Asset App Settings'

    name = fields.Char(default="System Setting", readonly=True)
    default_sender_id = fields.Many2one('tp.asset.borrower', string="Default Sender")
    default_sender_pos = fields.Char(related='default_sender_id.pos_id.name', string="Default Sender Position")
    default_sender_team = fields.Char(related='default_sender_id.team_id.name', string="Default Sender Team")

    DONT_NEED_MANAGER_CONFIRM = fields.Boolean(string="Dont need manager confirm", default=True)

    @api.model
    def create(self, vals):
        if self.search_count([]) > 0:
            raise UserError("Chỉ được phép có một bản ghi cấu hình duy nhất!")
        return super(TpAssetManagerSystemSettings, self).create(vals)

    def open_setting(self):
        setting = self.search([], limit=1)
        if not setting:
            setting = self.create({'name': 'System setting'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'tp.system.settings',
            'view_mode': 'form',
            'res_id': setting.id,
            'target': 'current',
            'context': {'create': False, 'delete': False},
        }