#app/models/permission.py
from extensions import db

# user <-> role(many-to-many)
tbl_user_roles = db.Table(
    "tbl_user_roles",
    db.Column("user_id", db.Integer, db.Foreignkey("tbl_users.id"), primary_key=True),
    db.Column("role_id", db.Integer, db.Foreignkey("tbl_uroles.id"), primary_key=True),
)

# role<-> permission(many-to-many)
tbl_user_permissions = db.Table(
    "tbl_user_permissions",
    db.Column("role_id", db.Integer, db.Foreignkey("tbl_roles.id"), primary_key=True),
    db.Column("permission_id", db.Integer, db.Foreignkey("tbl_permissions.id"), primary_key=True),
)
