import base64

from odoo import api, fields, models
from odoo.tools import file_open

PRIORITY = [("0", "Normal"), ("1", "Alta"), ("2", "Urgente")]
STATES = [
    ("new", "Recibido"),
    ("assigned", "Asignado"),
    ("in_progress", "En atención"),
    ("waiting", "Esperando cliente"),
    ("done", "Resuelto"),
    ("cancel", "Cancelado"),
]


class NodoperaTicket(models.Model):
    _name = "nodopera.ticket"
    _description = "Ticket de soporte"
    _inherit = ["mail.thread", "mail.activity.mixin", "portal.mixin"]
    _order = "priority desc, create_date desc"

    name = fields.Char("Asunto", required=True, tracking=True)
    number = fields.Char("Folio", readonly=True, copy=False, default="Nuevo", index=True)
    description = fields.Html("Descripción")
    partner_id = fields.Many2one("res.partner", "Cliente", required=True, index=True, tracking=True)
    contact_id = fields.Many2one("res.partner", "Contacto", tracking=True)
    equipment_id = fields.Many2one(
        "nodopera.equipment", "Equipo", tracking=True,
        domain="[('partner_id', '=', partner_id)]")
    priority = fields.Selection(PRIORITY, "Prioridad", default="0", tracking=True)
    state = fields.Selection(STATES, "Estado", default="new", required=True, tracking=True, group_expand="_group_expand_states")
    user_id = fields.Many2one("res.users", "Técnico", tracking=True, domain=[("share", "=", False)])
    channel = fields.Selection([
        ("portal", "Portal"), ("whatsapp", "WhatsApp"), ("email", "Correo"),
        ("phone", "Teléfono"), ("onsite", "En sitio"),
    ], "Canal", default="portal")
    closed_date = fields.Datetime("Fecha de cierre", readonly=True)
    rating = fields.Selection([("1", "1"), ("2", "2"), ("3", "3"), ("4", "4"), ("5", "5")], "Calificación")
    color = fields.Integer()

    @api.model
    def _group_expand_states(self, states, domain):
        return [key for key, _ in STATES if key != "cancel"]

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        for vals in vals_list:
            if vals.get("number", "Nuevo") == "Nuevo":
                vals["number"] = seq.next_by_code("nodopera.ticket") or "Nuevo"
            if vals.get("user_id") and vals.get("state", "new") == "new":
                vals["state"] = "assigned"
        return super().create(vals_list)

    def write(self, vals):
        if vals.get("state") == "done":
            vals.setdefault("closed_date", fields.Datetime.now())
        if vals.get("user_id") and "state" not in vals:
            for rec in self.filtered(lambda r: r.state == "new"):
                rec.state = "assigned"
        return super().write(vals)

    @api.depends("number", "name")
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"{rec.number} · {rec.name}" if rec.number else rec.name

    def _compute_access_url(self):
        super()._compute_access_url()
        for rec in self:
            rec.access_url = f"/my/tickets/{rec.id}"

    def action_take(self):
        self.write({"user_id": self.env.user.id, "state": "in_progress"})

    def action_done(self):
        self.write({"state": "done"})

    @api.model
    def _nodopera_setup_branding(self):
        """Pone nombre, logo y datos de contacto de NodOpera en la empresa principal."""
        company = self.env.ref("base.main_company")
        with file_open("nodopera_helpdesk/static/description/icon.png", "rb") as f:
            logo = base64.b64encode(f.read())
        company.write({
            "name": "NodOpera",
            "logo": logo,
            "email": "ulises@nodopera.com",
            "phone": "+52 33 2248 8131",
            "website": "https://nodopera.com",
            "city": "Zapopan",
        })
