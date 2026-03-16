#-------------------LABEL-----------------#
from odoo.modules.module import get_module_resource
class Fonts:
    ROBOTO_BOLD = get_module_resource('tp_asset_manager', 'static/src/fonts', 'Roboto_Condensed-Bold.ttf')
    ROBOTO_LIGHT = get_module_resource('tp_asset_manager', 'static/src/fonts', 'Roboto_Condensed-Light.ttf')

ASSET_POOL_LINK = "/asset/"
QR_LABEL_DPI = 203
LABEL_SUBTITLE = "TP Entertainment"

LABEL_SIZE = [
    ("50x10", "50 x 10 (5:1)"),
    ("40x20", "40 x 20 (2:1)"),
    ("30x20", "30 x 20 (3:2)"),
    ("25x15", "25 x 15 (5:3)"),
    ("30x30", "30 x 30 (1:1)"),
]

#------------------------------------------#

#---------------TEMPLATE-------------------#
class TemplateDocx:
    HANDOVER_REPORT_TEMPLATE_PATH = get_module_resource('tp_asset_manager', 'static/src/templates', 'HandoverReportTemplate.docx')
    RETRIEVAL_REPORT_TEMPLATE_PATH = get_module_resource('tp_asset_manager', 'static/src/templates', 'RetrievalReportTemplate.docx')

#-------------------------------------------#

#---------------KEY_TRANSE------------------#
from enum import Enum

class KeyTrans(Enum):
    LIKE_NEW = "Tốt"
    FAIR = "Trầy xước bên ngoài"

ASSET_CONDITION_MAP = {
    "lne": KeyTrans.LIKE_NEW,
    "fai": KeyTrans.FAIR,
}


ASSET_CONDITION = [
    ("lne", "Like New"),
    ("fai", "Fair"),
    ("dam", "Damaged"),
    ("dis", "Disposed")
]

BORROW_REQUEST_STATE = [
    ("pen", "Pending"),
    ("den", "Denied"),
    ("all", "Borrowing"),
    ("his", "History")
]

PREFIX_CODE = [
    ("A", "Accessories"),
    ("D", "Display"),
    ("E", "Equipment"),
    ("L", "Laptop"),
    ("P", "PC"),
    ("S", "Smart Phone/Phone")
]




