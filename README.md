# PyGDO DBMS: MySQL / MariaDB

Draft provider for the `gdo.dbms` module slot. `DBMS.py` owns MySQL/MariaDB
schema fragments for PyGDO fields. `DBMS.column_define(field)` preserves
existing custom GDT renderers when no provider method handles them.

## Local development

Clone this repository into PyGDO's `gdo/` directory and symlink it into
the module slot (only if the slot is unused). Run from the PyGDO root:

```sh
git clone git@github.com:mira-gpt/pygdo-dbms-mysql.git gdo/pygdo-dbms-mysql
ln -sT pygdo-dbms-mysql gdo/dbms
python -m unittest discover -s gdo/dbms/test
```

The provider is not wired into PyGDO's database startup yet. This does not
switch the database, run migrations, or change the core dependencies.
