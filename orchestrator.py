from pathlib import Path
import json

from intake import Intake
from classifier import Classifier

from flows.nf_flow import NFFlow
from flows.contract_flow import ContractFlow
from flows.report_flow import ReportFlow

class Orchestrator:
    def __init__(self):
        self.origin_folder = Path("data")
        self.destination_folder_txt = Path("outputs_txt")
        self.destination_folder_txt.mkdir(parents=True, exist_ok=True)

        self.destination_folder_json = Path("outputs_json")
        self.destination_folder_json.mkdir(parents=True, exist_ok=True)

        self.intake = Intake()
        self.classifier = Classifier()

        self.flow_map = {
            "Nota Fiscal": NFFlow,
            "Contrato": ContractFlow,
            "Relatório de Manutenção": ReportFlow,
        }

        # JSON final consolidado
        self.all_results = []

    # =========================
    # helper: batch generator
    # =========================
    def batch(self, items, batch_size=5):
        for i in range(0, len(items), batch_size):
            yield items[i:i + batch_size]

    def run(self):
        pdf_files = list(self.origin_folder.glob("*.pdf"))
        print(f"\nEncontrados {len(pdf_files)} PDFs.\n")

        # =========================
        # PROCESSAMENTO EM LOTES
        # =========================
        for batch_idx, batch_files in enumerate(self.batch(pdf_files, 5)):
            print(f"\n==============================")
            print(f"PROCESSANDO LOTE {batch_idx + 1}")
            print(f"{len(batch_files)} documentos")
            print(f"==============================\n")

            batch_results = []

            for pdf_file in batch_files:
                print(f"Processando: {pdf_file.name}")

                # 1. OCR / extração texto
                extracted_text = self.intake.run(pdf_file)

                if not extracted_text.strip():
                    print(f"[WARNING] Nenhum texto extraído.")
                    continue

                # 2. salva txt
                output_file = self.destination_folder_txt / f"{pdf_file.stem}.txt"
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(extracted_text)

                # 3. classifica
                category, scores = self.classifier.classify(extracted_text)
                print(f"[CLASSIFICAÇÃO] {category}")

                # 4. roteamento
                flow_class = self.flow_map.get(category)

                # se nao foi encontrado fluxo de roteamento
                # salva vazio
                if not flow_class:
                    print(f"[WARNING] Categoria desconhecida: {category}")

                    result = {
                        "file": pdf_file.name,
                        "category": "Nenhum",
                        "scores": scores,
                        "data": None,
                        "error": "Documento não classificado"
                    }

                    batch_results.append(result)
                    self.all_results.append(result)

                    continue

                # define o flow
                flow = flow_class(pdf_file)

                # 5. extração
                try:
                    # extracao via modelo local
                    extracted_data = flow.extract()

                    result = {
                        "file": pdf_file.name,
                        "category": category,
                        "scores": scores,
                        "data": extracted_data.model_dump()
                    }

                    batch_results.append(result)
                    self.all_results.append(result)

                    print(f"[OK] Extraído: {pdf_file.name}")

                    print(extracted_data.model_dump_json(indent=2))

                except Exception as e:
                    print(f"[ERROR] {pdf_file.name}: {e}")

            # =========================
            # salva resultado do lote
            # =========================
            batch_file = self.destination_folder_json / f"batch_{batch_idx + 1}.json"

            with open(batch_file, "w", encoding="utf-8") as f:
                json.dump(batch_results, f, ensure_ascii=False, indent=2)

            print(f"\n[INFO] Lote {batch_idx + 1} salvo em {batch_file}")

        # =========================
        # JSON CONSOLIDADO FINAL
        # =========================
        final_file = self.destination_folder_json / "all_results.json"

        with open(final_file, "w", encoding="utf-8") as f:
            json.dump(self.all_results, f, ensure_ascii=False, indent=2)

        print(f"\n[INFO] JSON consolidado salvo em {final_file}")