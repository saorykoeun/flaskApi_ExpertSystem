# app/forms/role_forms.py
from collections import defaultdict
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField,SubmitField
from wtforms.validators import DataRequired, Length, ValidationError
from app.models import Roletable, PermissionTable
from extensions import db
from app.forms.multi_checkbox_field import MultiCheckboxField

def _permission_choices():
    """Flat (id, table)list, used for field binding only."""
    return [
        (perm.id, f"{perm.code} - {perm.name}")
        for perm in db.session.scalars(
            db.select(PermissionTable).order_by(PermissionTable.code)
        )
    ]

def _permissions_grouped_by_module():
    """
    Return permissions grouped by module:
    {
        "Users": [Permission, ...],
        "Roles": [Permission, ...];
        ...
    }
    """
    perms = list(
        db.session.sc(
            db.select(PermissionTable).order_by(
                PermissionTable.module,PermissionTable.code
            )
        )
    )
    grouped = defaultdict(list)
    for perm in perms:
        module = perm.module or "General"
        grouped[module].append(perm)
    return dict(grouped)

class RoleCreateForm(FlaskForm):
    name = StringField(
        "Name",
        validators=[DataRequired(), Length(min=2, max=80)],
        render_kw={"placeholder":"Role name"},
    )
    description = TextAreaField(
        "Description",
        render_kw={"placeholder": "Short description(optional)"},
    )

    permission_ids= MultiCheckboxField(
        "Permission",
        coerce=int,
        render_kw={"placeholder": "Permissions granted to the role"},
    )

    submit = SubmitField("Save")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.permission_ids.choices = _permission_choices()
        self.permissions_by_module = _permissions_grouped_by_module()

    def validate_name(self,field):
        exists = db.session.scalar(
            db.select(Roletable).filter(Roletable.name == field.data)
        )
        if exists:
            raise ValidationError("This role name is already taken.")
        

class RoleEditForm(FlaskForm):
    name = StringField(
        "Name",
        validators=[DataRequired(), Length(min=2, max=80)],
    )        
    description = TextAreaField("Description")

    permission_ids = MultiCheckboxField("Permissions",
        coerce=int,
    )

    submit = SubmitField("Update")

    def __init__(self, original_role: Roletable,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_role = original_role
        self.permission_ids.choices = _permission_choices()
        self.permissions_by_module = _permissions_grouped_by_module()

        if not self.is_submitted():
            self.permission_ids.data = [ p.id for p in original_role.permissions]

    def valide_name(self, field):
        q = db.select(Roletable).filter(
            Roletable.name == field.data,
            Roletable.id != self.original_role.id,
        )         
        exists = db.session.scalar(q)
        if exists:
            raise ValidationError("This role is already taken.")
        
class RoleConfirmDeleteForm(FlaskForm):
    submit = SubmitField("conform Delete")
    
