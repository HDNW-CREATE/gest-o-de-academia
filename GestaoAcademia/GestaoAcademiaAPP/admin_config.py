from django.contrib.admin.apps import AdminConfig


class AcademiaAdminConfig(AdminConfig):
    """Troca o /admin/ padrão do Django pelo ADM personalizado da academia."""
    default_site = "GestaoAcademiaAPP.admin_site.AcademiaAdminSite"
