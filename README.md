# PyGDO DBMS: MySQL / MariaDB

Draft provider for the `gdo.dbms` module slot. `DBMS.py` owns MySQL/MariaDB
schema fragments for PyGDO fields. `DBMS.column_define(field)` preserves
existing custom GDT renderers when no provider method handles them.

## Local development

Keep this repository next to the PyGDO checkout and symlink it into the
module slot (only if the slot is unused):

```sh
ln -sT ../../pygdo-dbms-mysql pygdo/gdo/dbms
cd pygdo
python -m unittest discover -s gdo/dbms/test
```

The provider is not wired into PyGDO's database startup yet. This does not
switch the database, run migrations, or change the core dependencies.
