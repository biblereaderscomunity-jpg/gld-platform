from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

checks = {
    "Gestion des contacts": [
        "async function openContactsManagement",
        "gldContactSearch", "gldContactStatus", "gldContactType",
        "gldContactUpdate", "gldContactReply", "gldContactExport",
    ],
    "Gestion des contributions": [
        "gldContributionForm", "Enregistrer une contribution reçue",
        "gldContributionList", "Justificatif privé",
    ],
    "Applications numériques": [
        "async function openApplicationsManagement",
        "gldAppsForm", "gldAppsTranslation", "access_type",
        "launch_mode", "is_featured",
    ],
    "Formations": [
        "async function showTrainingPanel", "gldTrainingCourseEdit",
        "gldTrainingSessionForm", "gldTrainingLearner",
        "gldTrainingEnrollForm", "gldTrainingAttendance",
        "gldTrainingAssessment", "gldTrainingResult",
        "gldTrainingCertificate",
    ],
    "Rapports internationaux et paramètres": [
        "async function openInternationalReportsManagement",
        "async function openSystemSettingsManagement",
        "gldSetList", "gldSetAudit", "gldSetForm",
    ],
    "Gestion générique des rubriques": [
        "function renderCreateForm", "async function loadModuleList",
        "GLD_DASHBOARD_CONTENT_REGISTRY_V1",
        "GLD_DASHBOARD_COMPLETE_DETAILS_V2",
    ],
}
missing = []
for group, markers in checks.items():
    absent = [marker for marker in markers if marker not in source]
    if absent:
        missing.append(group + ": " + ", ".join(absent))

# Confirm that the content registry still points to the authenticated module collections.
endpoints = [
    "/api/v1/admin/projects", "/api/v1/admin/gallery",
    "/api/v1/admin/missions", "/api/v1/admin/youth-activities",
    "/api/v1/admin/resources", "/api/v1/admin/news",
    "/api/v1/admin/events", "/api/v1/admin/testimonies",
]
for endpoint in endpoints:
    if endpoint not in source:
        missing.append("Registre des contenus: " + endpoint)

scripts = re.findall(r"<script\\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    missing.append(f"Script dashboard inline attendu une fois, trouvé {len(scripts)}")
else:
    js = Path("/tmp/gld-dashboard-form-audit.js")
    js.write_text(scripts[0], encoding="utf-8")
    try:
        subprocess.run(["node", "--check", str(js)], check=True)
    except subprocess.CalledProcessError:
        missing.append("Syntaxe JavaScript du tableau de bord")

if missing:
    raise SystemExit("GLD dashboard form audit failed:\\n- " + "\\n- ".join(missing))

print("GLD dashboard form audit passed:")
for group in checks:
    print(" - " + group)
print(" - 8 registres de contenus")
print(" - Syntaxe JavaScript complète")
