from odoo import fields, models, api
from . import Config
from docxtpl import DocxTemplate
import base64
import io
from odoo.addons.tp_asset_manager.utils import NoAccentVietnamese as NoVNese
from . import Config

class BorrowerReportsWizard(models.TransientModel):
    _name = 'tp.asset.borrower.reports.wizard'
    _description = 'Wizard Reports'

    date  = fields.Date(
        string='Date',
        readonly=True,
        default=fields.Date.context_today
    )

    sender_id = fields.Many2one(
        'tp.asset.borrower',
        string='Sender',
        readonly=True
    )
    sender_job = fields.Char(related="sender_id.pos_id.name", string='Sender Job')
    sender_team = fields.Char(related="sender_id.team_id.name", string='Sender Team')

    receiver_id = fields.Many2one(
        'tp.asset.borrower',
        string='Receiver',
        readonly=True
    )
    receiver_job = fields.Char(related="receiver_id.pos_id.name", string='Receiver Job')
    receiver_team = fields.Char(related="receiver_id.team_id.name", string='Receiver Team')

    leader_id = fields.Many2one(
        related="receiver_id.team_id.leader_id",
        strimg="Leader Name",
        readonly=True
    )
    leader_job = fields.Char(
        related="receiver_id.team_id.leader_id.pos_id.name",
        strimg="Leader Job",
    )
    leader_team = fields.Char(
        related="receiver_id.team_id.leader_id.team_id.name",
        strimg="Leader Team",
    )

    line_ids = fields.One2many(
        'tp.asset.borrower.reports.wizard.line',
        'wizard_id',
        string='Handover Asset List'
    )

    def action_print_handover_report(self):
        self.ensure_one()

        new_doc = self.generate_handover_report()

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{new_doc._name}/{new_doc.id}/doc/{new_doc.name}?download=true',
            'target': 'self',
        }

    def action_print_retrieval_report(self):
        self.ensure_one()

        new_doc = self.generate_retrieval_report()

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{new_doc._name}/{new_doc.id}/doc/{new_doc.name}?download=true',
            'target': 'self',
        }

    def generate_handover_report(self):
        self.ensure_one()

        template_context = self.create_handover_report_context(
            self.sender_id, self.receiver_id, self.line_ids
        )

        doc = DocxTemplate(Config.TemplateDocx.HANDOVER_REPORT_TEMPLATE_PATH)
        doc.render(template_context)

        output = io.BytesIO()
        doc.save(output)
        output.seek(0)
        file_binary = base64.b64encode(output.read())
        output.close()

        doc_name = f"BBBG_{NoVNese.no_accent_vietnamese(self.receiver_id.name)}_{fields.Date.today()}.docx"
        new_doc = self.env['tp.document'].action_create_document(
            name=doc_name,
            binary_data=file_binary,
            borrower_id=self.receiver_id
        )

        return new_doc


    def create_handover_report_context(self, sender_id, receiver_id, line_ids):
        if not sender_id or not receiver_id:
            return {}

        today = fields.Date.today()
        context = {
            "D": today.day or "",
            "M": today.month or "",
            "Y": today.year or "",
            "NAME1": sender_id.name or "",
            "POS1": sender_id.pos_id.name or "",
            "DEP1": sender_id.team_id.name or "",
            "NAME2": receiver_id.name or "",
            "POS2": receiver_id.pos_id.name or "",
            "DEP2": receiver_id.team_id.name or "",
        }

        for i in range (10):
            if i + 1 <= len(line_ids):
                context[f"C{i + 1}"] = line_ids[i].asset_id_code or ""
                context[f"NA{i + 1}"] = line_ids[i].asset_id.name or ""

                raw_cond = line_ids[i].asset_asset_condition
                cond_enum = Config.ASSET_CONDITION_MAP.get(raw_cond) if raw_cond else None
                context[f"AC{i+1}"] = cond_enum.value if cond_enum else ""
                
                context[f"N{i + 1}"] = line_ids[i].note or ""
            else:
                context[f"C{i + 1}"] = ""
                context[f"NA{i + 1}"] = ""
                context[f"AC{i + 1}"] = ""
                context[f"N{i + 1}"] = ""
        return context

    def generate_retrieval_report(self):
        self.ensure_one()

        template_context = self.create_retrieval_report_context(
            self.sender_id,
            self.receiver_id,
            self.leader_id,
            self.line_ids
        )

        doc = DocxTemplate(Config.TemplateDocx.RETRIEVAL_REPORT_TEMPLATE_PATH)
        doc.render(template_context)

        output = io.BytesIO()
        doc.save(output)
        output.seek(0)
        file_binary = base64.b64encode(output.read())
        output.close()

        doc_name = f"BBTH_{NoVNese.no_accent_vietnamese(self.receiver_id.name)}_{fields.Date.today()}.docx"
        new_doc = self.env['tp.document'].action_create_document(
            name=doc_name,
            binary_data=file_binary,
            borrower_id=self.receiver_id
        )

        return new_doc

    def create_retrieval_report_context(self, sender_id, receiver_id, leader_id, line_ids):
        context = self.create_handover_report_context(sender_id, receiver_id, line_ids)
        if leader_id:
            context["NAME3"] = leader_id.name or ""
            context["DEP3"] = leader_id.team_id.name if leader_id.team_id else ""
            context["POS3"] = leader_id.pos_id.name if leader_id.pos_id else ""
        else:
            context["NAME3"] = ""
            context["DEP3"] = ""
            context["POS3"] = ""

        return context




class AssetHandoverWizardLine(models.TransientModel):
    _name = 'tp.asset.borrower.reports.wizard.line'
    _description = 'Line'

    wizard_id = fields.Many2one(
        'tp.asset.borrower.reports.wizard',
        string="Wizard Reference",
        ondelete='cascade'
    )

    asset_id = fields.Many2one('tp.asset', string='Name')
    asset_id_code = fields.Char(related="asset_id.id_code", string="Asset Code", readonly=True)
    asset_asset_condition = fields.Selection(related="asset_id.asset_condition", string="Asset Condition", readonly=True)
    asset_condition = fields.Text(related="asset_id.condition", string="Condition", readonly=True)
    asset_spec = fields.Text(related="asset_id.spec", string="Specifications", readonly=True)
    note = fields.Text(string="Note")
