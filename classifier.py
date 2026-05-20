import re
import unicodedata
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class Classifier:
    def __init__(self):
        # Queries refinadas com palavras exclusivas e criticas de cada categoria
        self.queries = {
            "Nota Fiscal": (
                "NF-e, fornecedor, CNPJ, itens (descricao, qtd, valor), valor total, montante"
            ),
            "Contrato": (
                "contratante, contratado, objeto do contrato, valor mensal"
            ),
            "Relatório de Manutenção": (
                "tecnico responsavel, equipamento, descricao do problema, situacao, solucao aplicada."
            )
        }

        # inicializa o vetor TF-IDF com as queries
        self.vectorizer = TfidfVectorizer()

        # pre-processa os textos das queries
        self.query_texts = [self.preprocess(text) for text in self.queries.values()]

        # converte os textos em vetores TF-IDF
        self.query_vectors = self.vectorizer.fit_transform(self.query_texts)

    def preprocess(self, text):
        """Transforma texto em lowercase, remove acentos e caracteres especiais"""
        text = text.lower()
        text = ''.join(c for c in unicodedata.normalize('NFD', text)
                       if unicodedata.category(c) != 'Mn')
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def classify(self, document_text):
        """
        Recebe o texto completo do documento e retorna:
        - categoria com maior similaridade (ou 'Nenhum' se empate/zero)
        - dicionário com scores de cada categoria
        """

        # antes disso tudo eh feito um pre-processamento de modo a deixa tudo lower-case e eliminar acentos
        document_text = self.preprocess(document_text)

        # Por decisão de projeto decidi não aplicar RAG devido ao curto tamanho dos documentos e alta eficiencia de extracao sem

        # converte o documento em vetor TF-IDF
        doc_vector = self.vectorizer.transform([document_text])

        # calcula a similaridade do documento com as queries
        similarities = cosine_similarity(doc_vector, self.query_vectors)[0]

        # associa cada categoria ao seu score de similaridade
        scores = {cat: float(sim) for cat, sim in zip(self.queries.keys(), similarities)}

        # obtem o maior score encontrado
        max_score = max(scores.values())

        # Ordena com base no score maximo
        best_categories = [cat for cat, score in scores.items() if score == max_score]

        if len(best_categories) != 1 or max_score == 0.0:
            best_category = "Nenhum"
        else:
            best_category = best_categories[0]

        return best_category, scores