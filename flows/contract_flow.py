from pydantic import BaseModel, ConfigDict

from flows.extract_flow import ExtractFlow


class ContractSchema(BaseModel):
    contratante: str
    contratado: str
    objeto: str
    data_vigencia: str
    valor_mensal: float

    model_config = ConfigDict(extra="forbid")


class ContractFlow(ExtractFlow):
    def __init__(self, filepath: str):
        super().__init__(
            filepath=filepath,
            output_model=ContractSchema
        )

    def system_prompt(self) -> str:
        return """
        Você extrai dados de contratos de prestação de serviços.

        Responda SOMENTE com JSON válido.
        Retorne apenas o objeto JSON.
        """

    def human_prompt(self, text: str) -> str:
        schema = ContractSchema.model_json_schema()

        return f"""
        Extraia os dados do contrato abaixo.

        Campos obrigatórios:
        - contratante
        - contratado
        - objeto
        - data_vigencia
        - valor_mensal

        Retorne SOMENTE um JSON válido
        seguindo exatamente este schema:

        {schema}

        Documento:
        {text}
        """