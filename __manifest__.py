# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Asset Manager',
    'version': '1.0',
    'summary': 'Manager asset of your TP company by QR Code',
    'sequence': 1,
    'description': """
        Nothing
    """,

    'category': 'Other',
    'depends': ['base', 'website'],
    'external_dependencies': {
        'python': [
            'segno',
            'docxtpl',
            'PIL',
        ],
    },
    'data': [
        'security/TpAssetSecurity.xml',
        'security/ir.model.access.csv',
        'views/Root.xml',
        'views/Assets.xml',
        'views/Category.xml',
        'views/Borrower.xml',
        'views/Teams.xml',
        'views/BorrowRequests.xml',
        'views/AssetCode.xml',
        'views/AssetLandingTemplate.xml',
        'views/Document.xml',
        'views/Positions.xml',
        'views/BorrowerReportsWizard.xml',
        'views/TpAssetManagerSystemSetting.xml',
        'data/CategoryInitData.xml',
        'data/TeamsData.xml',
        'data/PositionData.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'author': 'Vu Nam - Odoo dev - 0901586025',
}
