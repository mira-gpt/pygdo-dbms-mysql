class DBMS:
    """Draft MySQL/MariaDB schema renderer for PyGDO fields."""

    name = 'mysql'

    def column_define(self, field):
        # Dispatch on the class that owns the current renderer, not the most
        # specific class name. Keep custom module overrides working.
        owner = next(cls for cls in type(field).__mro__ if 'gdo_column_define' in vars(cls))
        renderer = getattr(self, f'_define_{owner.__name__}', None)
        return renderer(field) if renderer else field.gdo_column_define()

    @staticmethod
    def null(field):
        return ' NOT NULL' if field.is_not_null() else ''

    @staticmethod
    def default(field):
        return '' if field._initial is None else ' DEFAULT ' + field.quote(field._initial)

    def field(self, field, sql_type):
        return f'{field.get_name()} {sql_type}{self.null(field)}{self.default(field)}'

    @staticmethod
    def integer_type(field):
        # Preserve the existing schema mapping for now, including 2 -> MEDIUM.
        return {1: 'TINYINT', 2: 'MEDIUMINT', 8: 'BIGINT'}.get(field._bytes, 'INT')

    @staticmethod
    def charset(field):
        return {'UTF8': 'utf8mb4', 'ASCII': 'ascii'}.get(field._encoding.name, 'binary')

    def collation(self, field):
        charset = self.charset(field)
        if charset == 'binary':
            return ''
        return f" COLLATE {charset}{'_bin' if field._case_s else '_general_ci'}"

    def _define_GDT_Int(self, field):
        unsigned = 'UNSIGNED' if not field._signed else ''
        return f'{field.get_name()} {self.integer_type(field)} {unsigned} {self.null(field)} {self.default(field)}'

    def _define_GDT_AutoInc(self, field):
        return f'{field.get_name()} {self.integer_type(field)} UNSIGNED NOT NULL AUTO_INCREMENT'

    def _define_GDT_Bool(self, field):
        return f'{field.get_name()} TINYINT(1) {self.null(field)} {self.default(field)}'

    def _define_GDT_Float(self, field):
        return self.field(field, 'DOUBLE')

    def _define_GDT_Decimal(self, field):
        scale = field._digits_after
        return self.field(field, f'DECIMAL({field._digits_before + scale},{scale})')

    def _define_GDT_JSON(self, field):
        return f'{field.get_name()} JSON{self.null(field)}'

    def _define_GDT_Enum(self, field):
        choices = ','.join(field.quote(key) if key else "''" for key in field.init_choices()) or "''"
        return (f'{field.get_name()} ENUM ({choices}) CHARSET ascii COLLATE ascii_bin '
                f'{self.null(field)}{self.default(field)}')

    def _define_GDT_String(self, field):
        return (f'{field.get_name()} {field.gdo_varchar_define()}({field._max_len}) '
                f'CHARSET {self.charset(field)} {self.collation(field)} '
                f'{self.default(field)} {self.null(field)} ')

    def _define_GDT_Text(self, field):
        return (f'{field.get_name()} TEXT({field._max_len}) CHARSET {self.charset(field)}'
                f'{self.collation(field)} {self.default(field)} {self.null(field)} ')

    def _define_GDT_IP(self, field):
        if field._format == field.FORMAT_BINARY:
            return f'{field.get_name()} BINARY({field._max_len}) {self.default(field)} {self.null(field)} '
        return self._define_GDT_String(field)

    def _define_GDT_Date(self, field):
        return self.field(field, 'DATE ')

    def _define_GDT_DateTime(self, field):
        return self.field(field, f'DATETIME({field._millis})')

    def _define_GDT_Timestamp(self, field):
        return self.field(field, f'TIMESTAMP({field._millis})')

    def _define_GDT_Time(self, field):
        return self.field(field, f'TIME({field._millis})')

    def _define_WithObject(self, field):
        pk = field._table.primary_key_column()
        _, definition = self.column_define(pk).split(' ', 1)
        definition = definition.replace(' PRIMARY KEY', '').replace(' AUTO_INCREMENT', '')
        if not field.is_not_null():
            definition = definition.replace(' NOT NULL', '')
        return f'{field.get_name()} {definition}{self.default(field)}'

    @staticmethod
    def foreign_key(field):
        table = field._table
        return (f'FOREIGN KEY({field.get_name()}) REFERENCES {table.gdo_table_name()}'
                f'({table.primary_key_column().get_name()}) '
                f'ON UPDATE {field._on_delete} ON DELETE {field._on_delete}')

    @staticmethod
    def _define_GDT_Index(field):
        fields = ', '.join(field._index_fields)
        using = f' USING {field._index_using}' if field._index_using else ''
        return f'{field._index_type} {field.get_name()} ({fields}){using}'
