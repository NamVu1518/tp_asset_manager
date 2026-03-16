from odoo import fields, models, api
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from . import Config


class TpBorrowRequest(models.Model):
    _name = 'tp.asset.borrow.requests'
    _description = 'Asset Borrow Request'

    name = fields.Char(
        string = 'Borrow Request',
        compute = '_compute_name',
        readonly = True
    )

    start_date = fields.Date(
        default=fields.Datetime.now,
        string='Start Date'
    )

    end_date = fields.Date(
        string = 'End Date',
    )

    request_state = fields.Selection(
        selection = Config.BORROW_REQUEST_STATE,
        default = Config.BORROW_REQUEST_STATE[0][0],
        readonly = True,
        string = "Request State",
    )

    borrower_id = fields.Many2one(
        "tp.asset.borrower",
        string = "Borrower",
        required = True,
        ondelete = 'restrict',
        domain=[('is_active', '=', True)],
    )

    asset_id = fields.Many2one(
        "tp.asset",
        string = "Asset",
        required = True,
        ondelete = 'restrict',
        domain=[
            ('is_borrowable', '=', True),
            ('asset_condition', 'not in', ('dam', 'dis')),
            ('borrow_request_allow_id', '=', False)
        ],
    )

    asset_id_code = fields.Char(related="asset_id.id_code", string="Asset ID")
    asset_id_qr_link = fields.Char(related="asset_id.qr_link", string="Asset QR Link")

    @api.model
    def create_new_request(self, asset, borrower):
        vals = {
            'asset_id': asset.id,
            'borrower_id': borrower.id,
            'start_date': fields.Datetime.now(),
            'request_state': 'pen',
        }

        new_req = self.create(vals)
        return new_req

    def action_allow(self):
        for record in self:
            if record.asset_id.asset_condition in ('dis','dam'):
                raise ValidationError(
                        "Tài sản này đang có trạng thái hỏng hoặc đã thanh lý, hãy từ chối yêu cầu."
                    )

            record.request_state = 'all'
            record.start_date = fields.Datetime.now()
            record.register_for_asset(record.asset_id, record)

    def action_deny(self):
        for record in self:
            record.request_state = 'den'
            record.unregister_for_asset(record.asset_id)
            record.end_date = fields.Datetime.now()

    def action_bring_to_history(self):
        for record in self:
            record.request_state = 'his'
            record.unregister_for_asset(record.asset_id)
            record.end_date = fields.Datetime.now()

    def register_for_asset(self, asset_id, record):
        if asset_id:
            asset_id.borrow_request_allow_id = record

    def unregister_for_asset(self, asset_id):
        if asset_id:
            asset_id.borrow_request_allow_id = False

    @api.depends("asset_id", "borrower_id")
    def _compute_name(self):
        for request in self:
            borrower = request.borrower_id.name or "Someone"
            asset = request.asset_id.name or "Something"
            request.name = borrower + " borrowed " + asset

    @api.constrains('request_state', 'asset_id')
    def _check_unicity_borrowing(self):
        for record in self:
            if record.request_state == 'all':
                overlap = self.search([
                    ('asset_id', '=', record.asset_id.id),
                    ('request_state', '=', 'all'),
                    ('id', '!=', record.id)
                ], limit=1)
                if overlap:
                    raise ValidationError(
                        "Tài sản này đang có người mượn, không thể duyệt!"
                    )


    @api.constrains('asset_id')
    def _check_asset_condition(self):
        for record in self:
            if record.asset_id:
                if not record.asset_id.is_borrowable:
                    raise ValidationError("Tài sản này không được thiết lập để cho mượn!")

                if record.asset_id.asset_condition in ("dis", "dam"):
                    raise ValidationError("Tài sản này đang hỏng hoặc đã thanh lý, không thể mượn.")
