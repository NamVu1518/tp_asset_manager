from odoo import fields, models, api
from . import Config
import datetime

class AssetCode(models.Model):
    _name = 'tp.code.manager'
    _description = 'Code'

    name = fields.Selection(
        selection = Config.PREFIX_CODE,
        required = True,
        default = Config.PREFIX_CODE[0][0],
        string = "Prefix Code"
    )

    count = fields.Integer(
        default=0,
        string="Count"
    )

    year_code = fields.Integer(string="Year Code")

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Prefix must be unique!'),
    ]

    @api.model
    def get_or_create_prefix(self, prefix):
        record = self.search([('name', '=', prefix)], limit=1)
        if not record:
            record = self.create({
                'name': prefix,
                'count': 0,
                'year_code': 0,
            })
            record.action_reset_for_new_year()
        return record

    def action_add_count_one(self):
        if self.action_get_year_code() != self.year_code:
            self.action_reset_for_new_year()
        self.count += 1

    def action_reset_count(self):
        self.count = 0

    def action_get_year_code(self):
        return datetime.datetime.now().year % 100

    def action_reset_for_new_year(self):
        self.action_reset_count()
        self.year_code = self.action_get_year_code()





