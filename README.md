# Pipeline Inteligente de Extração e Classificação de Documentos

Este projeto consiste em um pipeline automatizado para processar, classificar e extrair dados estruturados de documentos PDF (como Notas Fiscais, Contratos e Relatórios de Manutenção). Ele combina técnicas de OCR, processamento vetorial leve para classificação e Large Language Models (LLMs) locais para extração precisa de dados mapeados via Pydantic.

---

## Pré-requisitos e Dependências

O projeto foi desenvolvido e homologado em ambiente **Windows**, exigindo alguns binários portáveis na raiz do projeto. 

### 1. Binários Locais (Obrigatório para Windows)
Para que o pipeline funcione corretamente no Windows, certifique-se de colocar as seguintes pastas exatamente na raiz do projeto:
*   **`Tesseract-OCR/`**: Pasta contendo o executável `tesseract.exe` e os dados de idioma (`tessdata/por.traineddata`).
*   **`poppler-26.02.0/`**: Pasta do Poppler contendo a estrutura `Library/bin` para conversão de PDFs em imagens.

**Nota para Linux/Ubuntu:** Caso vá rodar o projeto em um ambiente Linux, essas pastas locais **não são necessárias**. Você pode instalar as dependências diretamente pelos gerenciadores de pacotes do sistema:
> ```bash
> sudo apt update
> sudo apt install tesseract-ocr tesseract-ocr-por poppler-utils

**Pacotes Python**
Python 3.14.5
Instale as bibliotecas requeridas executando:

> pip install pdfplumber pytesseract pdf2image scikit-learn langchain-core langchain-ollama pydantic

**Modelo de Linguagem Local (Ollama)**
A extração de dados é realizada utilizando um modelo open-source rodando 100% localmente para garantir a privacidade e o custo zero de API.

Baixe e instale o Ollama.

No terminal, execute o comando abaixo para baixar e inicializar o modelo utilizado:

> ollama run qwen2.5:1.5b

**Justificativa da Arquitetura**

A arquitetura deste pipeline aplica cada tecnologia estritamente onde ela gera o maior valor com o menor custo computacional. Como documentos do mundo real frequentemente chegam digitalizados (scans ou fotos), estabelecemos uma estratégia de recepção resiliente: o pipeline tenta uma abordagem otimista e veloz usando extração direta de texto; caso falhe ou encontre um arquivo sem camada de texto nativa, ativa automaticamente um mecanismo de fallback baseado em OCR híbrido (pdf2image e pytesseract).

Uma vez obtido o texto bruto, o maior desafio reside na classificação antes da extração. Utilizar modelos de linguagem (LLMs) nesta etapa geraria uma latência proibitiva e desperdício de processamento local. Em vez disso, optei por um classificador matemático leve utilizando vetorização TF-IDF e Similaridade de Cosseno do scikit-learn. Cruzando o documento com queries conceituais estáticas, a triagem e o roteamento para o fluxo correto ocorrem em milissegundos com precisão cirúrgica.

Finalmente, a extração de entidades adota o padrão de design Template Method através da classe abstrata ExtractFlow. Ela centraliza o consumo do modelo local qwen2.5:1.5b via Ollama e delega às classes filhas especialistas (NFFlow, ContractFlow, ReportFlow) apenas a definição dos prompts e dos contratos de dados (Pydantic). Essa abordagem garante tipagem estrita, isolamento de escopo e alta escalabilidade para novos tipos de documentos.