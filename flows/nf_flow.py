from typing import List

from pydantic import BaseModel, ConfigDict

from flows.extract_flow import ExtractFlow


class NFItemSchema(BaseModel):
    descricao: str
    quantidade: float
    valor_unitario: float
    valor_total: float

    model_config = ConfigDict(extra="forbid")


class NFSchema(BaseModel):
    fornecedor: str
    cnpj: str
    data: str
    itens: List[NFItemSchema]
    valor_total: float

    model_config = ConfigDict(extra="forbid")


class NFFlow(ExtractFlow):
    def __init__(self, filepath: str):
        super().__init__(
            filepath=filepath,
            output_model=NFSchema
        )

    def system_prompt(self) -> str:
        return """
        Você extrai dados de notas fiscais.

        Responda SOMENTE com JSON válido.
        Retorne apenas o objeto JSON.
        """

    def human_prompt(self, text: str) -> str:
        schema = NFSchema.model_json_schema()

        return f"""
        Extraia os dados da nota fiscal abaixo.

        Retorne SOMENTE um JSON válido
        seguindo exatamente este schema:

        {schema}

        Documento:
        {text}
        """