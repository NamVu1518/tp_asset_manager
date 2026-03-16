from odoo import fields, models, api
from . import Config
import segno
from PIL import Image, ImageDraw, ImageFont
import io
import base64

class TpAsset(models.Model):
    _name = 'tp.asset'
    _description = 'Asset Management'

    is_borrowable = fields.Boolean(string = "Borrowable", default = True)
    category_id = fields.Many2one(
        'tp.category',
        string='Category',
        ondelete='restrict',
        domain="[('prefix_code', '!=', False)]"
    )

    category_name = fields.Char(
        string='Category',
        readonly=True,
        related="category_id.category_name",
    )

    borrower_id = fields.Many2one(
        'tp.asset.borrower',
        string='Borrower',
        compute='_compute_borrower_id',
        readonly=True,
        ondelete='set null',
    )

    borrow_request_ids = fields.One2many(
        'tp.asset.borrow.requests',
        'asset_id',
        string = 'Request ID',
    )

    borrow_request_allow_id = fields.Many2one(
        'tp.asset.borrow.requests',
        string = 'Borrow Request Info',
        readonly = True,
        ondelete = 'set null',
        compute = "_compute_borrow_request_allow_id",
        store = True,
    )


    name = fields.Char(string='Name', required=True)
    spec = fields.Text(string='Specifications')
    condition = fields.Text(string='Condition')
    purchase_date = fields.Date(string='Purchase Date')
    warranty_expiry = fields.Date(string='Warranty Expiry')

    repair_history_ids = fields.One2many(
        'tp.asset.repair.history',
        'asset_id',
        string = 'Repair History',
    )

    asset_image_ids = fields.One2many(
        'tp.asset.image',
        "asset_id",
        string="Images"
    )

    asset_condition = fields.Selection(
        selection = Config.ASSET_CONDITION,
        default = Config.ASSET_CONDITION[0][0],
        string = "Asset Condition",
    )

    # Trường tạm để upload
    upload_ids = fields.Many2many('ir.attachment', string="Upload")

    @api.model_create_multi
    def create(self, vals_list):
        # Xử lý khi tạo mới tài sản
        records = super(TpAsset, self).create(vals_list)
        for record in records:
            if record.upload_ids:
                record._transfer_attachments_to_images()
        return records

    def write(self, vals):
        # Gọi super trước để cập nhật data
        res = super(TpAsset, self).write(vals)

        # Nếu có upload file mới
        if 'upload_ids' in vals:
            self._transfer_attachments_to_images()
        return res

    def _transfer_attachments_to_images(self):
        """Hàm phụ trách chuyển file từ attachment sang model ảnh"""
        for record in self:
            for attachment in record.upload_ids:
                self.env['tp.asset.image'].create({
                    'asset_id': record.id,
                    'image': attachment.datas,
                })
            # Dùng lệnh SQL hoặc write với context để tránh lặp vô hạn
            super(TpAsset, record).write({'upload_ids': [(5, 0, 0)]})

    @api.depends('borrow_request_ids')
    def _compute_borrower_id(self):
        for record in self:
            record.borrower_id = False
            if record.borrow_request_allow_id:
                record.borrower_id = record.borrow_request_allow_id.borrower_id

    @api.depends("asset_condition")
    def _compute_borrow_request_allow_id(self):
        for asset in self:
            current_val = asset.borrow_request_allow_id

            if asset.asset_condition in ('dis', 'dam'):
                if current_val:
                    current_val.action_bring_to_history()

            asset.borrow_request_allow_id = current_val



class TpAssetImage(models.Model):
    _name = 'tp.asset.image'
    _description = 'Image'
    _rec_name = 'id'

    image = fields.Binary(string='Image', required=True, attachment=True)
    asset_id = fields.Many2one(
        'tp.asset',
        string='Asset',
        attachment=True,
        ondelete='cascade'
    )



class TpAssetCode(models.Model):
    _inherit = 'tp.asset'

    id_code = fields.Char(
        string='ID Code',
        readonly=True,
    )

    _sql_constraints = [
        ('id_code_unique', 'unique(id_code)', 'ID Code must be unique!')
    ]

    @api.onchange('category_id')
    def action_render_code(self):
        for asset in self:
            if not asset.category_id or not asset.category_id.prefix_code:
                if asset.id_code:
                    asset.id_code = ""
                return

            prefix_record = (
                self.env['tp.code.manager'].get_or_create_prefix(asset.category_id.prefix_code)
            )

            prefix_code = prefix_record.name
            year_code = prefix_record.year_code
            order_code = self._encode_base36(prefix_record.count + 1)

            asset.id_code = f"{prefix_code}{year_code}{order_code}"


    def _encode_base36(self, number):
        chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        if number <= 0:
            return "00"

        res = ""
        while number > 0:
            number, i = divmod(number, 36)
            res = chars[i] + res

        return res.zfill(2)


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("category_id"):
                category = self.env['tp.category'].browse(vals["category_id"])
                vals["id_code"] = self.get_code(category.prefix_code)

        records = super().create(vals_list)
        return records


    def write(self, vals):
        if 'category_id' not in vals:
            return super().write(vals)

        category_id = vals["category_id"]
        if category_id:
            category = self.env['tp.category'].browse(vals["category_id"])
            prefix_code = category.prefix_code
            vals['id_code'] = self.get_code(prefix_code)
        else:
            vals['id_code'] = self.get_code("")

        return super().write(vals)


    def get_code(self, prefix_code):
        if not prefix_code:
            return ""

        prefix_record = self.env['tp.code.manager'].get_or_create_prefix(prefix_code)
        prefix_record.action_add_count_one()
        prefix_code = prefix_record.name

        year_code = prefix_record.year_code
        order_code = self._encode_base36(prefix_record.count)

        return f"{prefix_code}{year_code}{order_code}"



class TpAssetQrAndLink(models.Model):
    _inherit = 'tp.asset'

    qr_link = fields.Char(
        string = "QR Link",
        compute = "_compute_qr_link"
    )

    qr_code = fields.Binary(
        string = "QR Code",
        compute = "_compute_qr_code"
    )

    label_size = fields.Selection(
        string = "Label Size",
        selection = Config.LABEL_SIZE,
        default="40x20",
    )

    qr_label = fields.Binary(
        string = "QR Label",
        compute = "_compute_qr_label"
    )

    is_rotate_qr_label = fields.Boolean(
        string = "Is Rotate QR Label",
        default = False,
    )

    @api.depends('id_code')
    def _compute_qr_link(self):
        for asset in self:
            if asset.id_code:
                base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
                asset.qr_link = base_url + Config.ASSET_POOL_LINK + asset.id_code
            else:
                asset.qr_link = ""

    @api.depends('qr_link')
    def _compute_qr_code(self):
        for asset in self:
            if asset.qr_link:
                out = io.BytesIO()
                qrcode = segno.make_qr(self.qr_link)
                qrcode.save(out, kind='png', scale=10)
                asset.qr_code = base64.b64encode(out.getvalue())
            else:
                asset.qr_code = False

    @api.depends('qr_code', 'label_size', 'is_rotate_qr_label')
    def _compute_qr_label(self):
        for asset in self:
            if asset.qr_code and asset.label_size:
                asset.qr_label = asset.get_qr_label_by_size(asset.label_size)
            else:
                asset.qr_label = False


    def create_label(self, width, height,
                     qr_img_size, qr_img_x, qr_img_y,
                     fontsize_id_code, fontsize_subtitle,
                     subtitle_x, subtitle_y,
                     id_code_x, id_code_y,
                     is_rotate):
        label = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(label)

        qr_raw = base64.b64decode(self.qr_code)
        qr_img = Image.open(io.BytesIO(qr_raw)).convert("RGB")

        qr_img = qr_img.resize((qr_img_size, qr_img_size), Image.Resampling.LANCZOS)

        qr_img_x = qr_img_x if qr_img_x >= 0 else int((width - qr_img_size) / 2)
        label.paste(qr_img, (qr_img_x, qr_img_y))
        font_id_code = ImageFont.truetype(Config.Fonts.ROBOTO_BOLD, fontsize_id_code)
        font_subtitle = ImageFont.truetype(Config.Fonts.ROBOTO_LIGHT, fontsize_subtitle)

        subtitle_x = subtitle_x if subtitle_x >= 0 else int((width - draw.textlength(Config.LABEL_SUBTITLE or '', font=font_subtitle)) / 2)
        draw.text((subtitle_x, subtitle_y), Config.LABEL_SUBTITLE, fill="black", font=font_subtitle)

        id_code_x = id_code_x if id_code_x >= 0 else int((width - draw.textlength(self.id_code or '', font=font_id_code)) / 2)
        draw.text((id_code_x, id_code_y), self.id_code or '', fill="black", font=font_id_code)

        if is_rotate:
            label = label.transpose(Image.Transpose.ROTATE_90)

        out = io.BytesIO()
        label.save(out, format="PNG", dpi=(Config.QR_LABEL_DPI, Config.QR_LABEL_DPI))

        return base64.b64encode(out.getvalue())

    def get_qr_label_by_size(self, qr_label_size):
        match qr_label_size:
            case "40x20":
                return self.create_label(
                    320, 160,
                    160, 0, 0,
                    52, 20,
                    160, 35,
                    160, 60,
                    self.is_rotate_qr_label
                )
            case "30x20":
                return self.create_label(
                    160, 240,
                    160, 0, 0,
                    44, 16,
                    -1, 150,
                    -1, 165,
                    not self.is_rotate_qr_label
                )
            case "25x15":
                return self.create_label(
                    159, 265,
                    159, 0, 0,
                    44, 16,
                    -1, 160,
                    -1, 175,
                    not self.is_rotate_qr_label
                )
            case "30x30":
                return self.create_label(
                    160, 160,
                    100, -1,25,
                    32, 16,
                    -1, 10,
                    -1, 120,
                    not self.is_rotate_qr_label
                )
            case "50x10":
                return self.create_label(
                    400, 80,
                    80, 90,0,
                    50, 19,
                    170, 10,
                    170, 25,
                    self.is_rotate_qr_label
                )
            case _:
                return False







