from pydantic import BaseModel, ConfigDict

from flows.extract_flow import ExtractFlow


class ReportSchema(BaseModel):
    data: str
    tecnico_responsavel: str
    equipamento: str
    problema: str
    solucao: str

    model_config = ConfigDict(extra="forbid")


class ReportFlow(ExtractFlow):
    def __init__(self, filepath: str):
        super().__init__(
            filepath=filepath,
            output_model=ReportSchema
        )

    def system_prompt(self) -> str:
        return """
        Você extrai dados de relatórios de manutenção.

        Responda SOMENTE com JSON válido.
        Retorne apenas o objeto JSON.
        """

    def human_prompt(self, text: str) -> str:
        schema = ReportSchema.model_json_schema()

        return f"""
        Extraia os dados do relatório de manutenção abaixo.

        Campos obrigatórios:
        - data
        - tecnico_responsavel
        - equipamento
        - problema
        - solucao

        Retorne SOMENTE um JSON válido
        seguindo exatamente este schema:

        {schema}

        Documento:
        {text}
        """