from odoo import fields, models

class TpDocument(models.Model):
    _name = 'tp.document'
    _description = 'Document'
    _order = 'id desc'

    name = fields.Char(string='Root Name', required=True)
    doc = fields.Binary(string='Document', attachment=True, required=True)

    borrower_id = fields.Many2one(
        "tp.asset.borrower",
        string='Borrower'
    )

    def action_create_document(self, name, binary_data, borrower_id):
        return self.create({
            'name': name,
            'doc': binary_data,
            'borrower_id': borrower_id.id,
        })

    def action_delete_document(self):
        return self.unlink()