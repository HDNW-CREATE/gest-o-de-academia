from django.apps import AppConfig


class GestaoAcademiaAppConfig(AppConfig):
    name = "GestaoAcademiaAPP"
    # O "label" continua "academia" para manter os nomes das tabelas do banco
    # (academia_aluno, academia_plano, ...) e as migrations já existentes.
    label = "academia"
    verbose_name = "Gestão de Academia"
