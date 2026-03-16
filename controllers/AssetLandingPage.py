from odoo import http
from odoo.http import request
from . import Setup
from odoo.exceptions import AccessError, UserError

class AssetLandingPage(http.Controller):
    @http.route('/asset/<string:asset_code>', auth='public', website=True)
    def asset_landing_page(self, asset_code, **kwargs):
        asset = request.env['tp.asset'].sudo().search([('id_code', '=', asset_code)], limit=1)
        borrowers = request.env['tp.asset.borrower'].sudo().search([])

        if not asset:
            return request.not_found()

        can_borrow = (
            not asset.borrow_request_allow_id and
            asset.is_borrowable and
            asset.asset_condition not in ('dis', 'dam')
        )

        if can_borrow:
            return request.render('tp_asset_manager.asset_landing_page_submit_template', {
                'asset': asset,
                'borrowers': borrowers,
            })
        else:
            return request.render('tp_asset_manager.asset_landing_page_view_template', {
                'asset': asset,
            })



    @http.route('/asset/borrow/submit', type='http', auth="public", methods=['POST'], csrf=True)
    def handle_borrow_submit(self, **post):
        asset_id = post.get('asset_id')
        email = post.get('borrower_email')

        if not asset_id or not email:
            return request.render('tp_asset_manager.asset_landing_page_error_template', {'message': 'Thiếu thông tin yêu cầu.'})

        borrower = request.env['tp.asset.borrower'].sudo().search([('email', '=', email)], limit=1)
        if not borrower:
            return request.render('tp_asset_manager.asset_landing_page_error_template', {'message': 'Email không tồn tại trong hệ thống.'})

        asset = request.env['tp.asset'].sudo().browse(int(asset_id))
        if not asset.exists():
            return request.render('tp_asset_manager.asset_landing_page_error_template', {'message': 'Tài sản không tồn tại.'})

        new_request = request.env['tp.asset.borrow.requests'].sudo().create_new_request(asset, borrower)

        settings = request.env['tp.system.settings'].search([], limit=1)
        if settings.DONT_NEED_MANAGER_CONFIRM:
            new_request.action_allow()

        return request.render('tp_asset_manager.asset_landing_page_success_template', {
            'message': 'Đăng kí thành công',
            'asset': asset,
            'borrower': borrower
        })




