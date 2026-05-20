from abc import ABC, abstractmethod
from pathlib import Path
from typing import Type

import json
import re

from pydantic import BaseModel, ValidationError

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama


class ExtractFlow(ABC):
    def __init__(
        self,
        filepath: str,
        # modelo de saída baseado em Pydantic
        output_model: Type[BaseModel],
        model="qwen2.5:1.5b"
    ):
        self.filepath = Path(filepath)
        self.folder_path = Path("outputs_txt")
        self.output_model = output_model

        self.llm = ChatOllama(
            model=model,
            temperature=0,
            format="json" # ajuda o modelo a ja pensar o formato da saida em json
        )

    @abstractmethod
    def system_prompt(self) -> str:
        pass

    @abstractmethod
    def human_prompt(self, text: str) -> str:
        pass

    def load_text(self) -> str:
        txt_file = self.folder_path / (self.filepath.stem + ".txt")

        if not txt_file.exists():
            print(f"[WARNING] Arquivo {txt_file.name} não encontrado.")
            return ""

        with open(txt_file, "r", encoding="utf-8") as f:
            return f.read().strip()

    def clean_output(self, output: str) -> str:
        return re.sub(r"```json|```", "", output).strip()

    def parse_json(self, output: str) -> dict:
        return json.loads(output)

    def validate_output(self, output: str) -> BaseModel:
        return self.output_model.model_validate_json(output)

    def extract(self):
        text = self.load_text()

        if not text:
            print("[WARNING] Arquivo vazio.")
            return {}

        messages = [
            # define o contexto e regras para o modelo
            SystemMessage(content=self.system_prompt()),
            # envia o texto/pergunta do usuário
            HumanMessage(content=self.human_prompt(text))
        ]

        try:
            response = self.llm.invoke(messages)
            output = response.content.strip()

            output = self.clean_output(output)

            # mantém parse json original
            self.parse_json(output)

            # valida schema fortemente com pydantic
            validated = self.validate_output(output)

            return validated

        except ValidationError as e:
            print("[VALIDATION ERROR]")
            print(e)

            return None

        except Exception as e:
            print(f"[ERROR] {e}")
            return None