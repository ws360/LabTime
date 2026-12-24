import csv
import io
from datetime import date

from flask import Blueprint, jsonify, render_template, Response

from models import SERVICES, last_checked

main_bp = Blueprint("main", __name__)


def _enrich(service_dict: dict) -> dict:
    """Add computed fields: daysUntilEol, risk, riskOrder. Marks a service End of Life once its date passes."""
    eol = service_dict.get("eolDate")
    if eol:
        eol_date = date.fromisoformat(eol)
        service_dict["daysUntilEol"] = (eol_date - date.today()).days
        if service_dict["daysUntilEol"] < 0:
            service_dict["status"] = "End of Life"
    else:
        service_dict["daysUntilEol"] = None

    status = service_dict["status"]
    days = service_dict["daysUntilEol"]

    if status == "End of Life":
        risk = "Critical"
    elif status == "Deprecated" and days is not None and days < 365:
        risk = "Critical"
    elif status == "Deprecated":
        risk = "High"
    elif status == "GA" and service_dict.get("replacement"):
        risk = "Medium"
    else:
        risk = "Low"

    service_dict["risk"] = risk
    service_dict["riskOrder"] = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}[risk]
    return service_dict


def _get_services() -> list[dict]:
    return [_enrich(s.to_dict()) for s in SERVICES]


@main_bp.route("/")
def index():
    return render_template("index.html", last_checked=last_checked())


@main_bp.route("/api/services")
def api_services():
    return jsonify(_get_services())


@main_bp.route("/api/export")
def api_export():
    services = _get_services()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Service Name", "Description", "Category", "Status",
        "GA Date", "End of Support", "Days to EOL",
        "Risk Level", "Replacement", "Source", "Checked On",
    ])
    for s in services:
        writer.writerow([
            s["name"], s["desc"], s["category"], s["status"],
            s["gaDate"] or "", s["eolDate"] or "",
            s["daysUntilEol"] if s["daysUntilEol"] is not None else "",
            s["risk"], s["replacement"] or "",
            s["sourceUrl"] or "", s["checkedOn"] or "",
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=azure-lifecycle-report.csv"},
    )
