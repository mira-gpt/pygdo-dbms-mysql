import unittest
from types import SimpleNamespace
from unittest.mock import patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.core.GDT_AutoInc import GDT_AutoInc
from gdo.core.GDT_Bool import GDT_Bool
from gdo.core.GDT_Char import GDT_Char
from gdo.core.GDT_Decimal import GDT_Decimal
from gdo.core.GDT_Enum import GDT_Enum
from gdo.core.GDT_Float import GDT_Float
from gdo.core.GDT_Index import GDT_Index
from gdo.core.GDT_Int import GDT_Int
from gdo.core.GDT_JSON import GDT_JSON
from gdo.core.GDT_Object import GDT_Object
from gdo.core.GDT_String import GDT_String
from gdo.core.GDT_Text import GDT_Text
from gdo.date.GDT_Date import GDT_Date
from gdo.date.GDT_DateTime import GDT_DateTime
from gdo.date.GDT_Time import GDT_Time
from gdo.date.GDT_Timestamp import GDT_Timestamp
from gdo.dbms import module_dbms
from gdo.net.GDT_IP import GDT_IP


class MySQLSchemaTest(unittest.TestCase):
    dbms = module_dbms.dbms

    def setUp(self):
        mode = patch.object(Application, 'get_mode', return_value=Mode.render_cli)
        mode.start()
        self.addCleanup(mode.stop)

    def test_existing_schema_fragments_are_preserved(self):
        fields = (
            GDT_Int('signed').bytes(1), GDT_Int('unsigned').bytes(2).unsigned().initial('3'),
            GDT_AutoInc('id').bytes(8), GDT_Bool('active').not_null(), GDT_Float('weight'),
            GDT_Decimal('price').digits(8, 2), GDT_JSON('payload').not_null(),
            GDT_Enum('state').choices({'open': 'Open', 'closed': 'Closed'}).initial('open'),
            GDT_String('name').not_null().initial('Name'), GDT_Char('code').ascii().case_s(),
            GDT_Text('body'), GDT_IP('ip_text'), GDT_IP('ip_bytes').binary(),
            GDT_Date('calendar_day'), GDT_DateTime('local_time'), GDT_Timestamp('created'),
            GDT_Time('duration'), GDT_Index('idx').index_fields('name', 'code'),
        )
        for field in fields:
            with self.subTest(field=field.get_name()):
                self.assertEqual(self.dbms.column_define(field), field.gdo_column_define())

    def test_object_fields_use_reference_types_without_auto_increment(self):
        key = GDT_AutoInc('item_id').bytes(8)
        table = SimpleNamespace(primary_key_column=lambda: key, gdo_table_name=lambda: 'items')
        for field in (GDT_Object('item_ref').table(table).cascade_delete(),
                      GDT_Object('item_other').table(table).not_null()):
            with self.subTest(field=field.get_name()):
                self.assertEqual(self.dbms.column_define(field), field.gdo_column_define())
                self.assertEqual(self.dbms.foreign_key(field), field.column_define_fk())

    def test_custom_field_renderer_is_not_replaced(self):
        class CustomString(GDT_String):
            def gdo_column_define(self):
                return 'custom TEXT'

        self.assertEqual(self.dbms.column_define(CustomString('custom')), 'custom TEXT')
