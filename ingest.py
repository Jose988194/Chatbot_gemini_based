from pathlib import Path
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rag import get_collection, embed_texts, EMBEDDING_PROVIDER

DOCS_DIR = Path("docs")
BATCH_SIZE = 50


def ingest_pdfs():
    pdf_files = sorted(DOCS_DIR.glob("*.pdf"))
    if not pdf_files:
        print(f"No se encontraron archivos PDF en '{DOCS_DIR}/'.")
        return

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
    )

    all_ids = []
    all_texts = []
    all_metadatas = []

    for pdf_path in pdf_files:
        print(f"Procesando: {pdf_path.name}")
        reader = PdfReader(pdf_path)

        for page_num, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if not text:
                continue

            chunks = splitter.split_text(text)
            for idx, chunk in enumerate(chunks):
                chunk_id = f"{pdf_path.name}_p{page_num}_c{idx}"
                all_ids.append(chunk_id)
                all_texts.append(chunk)
                all_metadatas.append({
                    "source": pdf_path.name,
                    "page": page_num,
                })

    if not all_texts:
        print("No se pudo extraer texto de los PDFs (¿son PDFs escaneados como imagen?).")
        return

    collection = get_collection()
    print(f"Generando embeddings ({EMBEDDING_PROVIDER}) para {len(all_texts)} fragmentos...")

    for i in range(0, len(all_texts), BATCH_SIZE):
        batch_ids = all_ids[i : i + BATCH_SIZE]
        batch_texts = all_texts[i : i + BATCH_SIZE]
        batch_metas = all_metadatas[i : i + BATCH_SIZE]

        embeddings = embed_texts(batch_texts)
        collection.upsert(
            ids=batch_ids,
            documents=batch_texts,
            embeddings=embeddings,
            metadatas=batch_metas,
        )

    print(f"Listo: {len(all_texts)} fragmentos indexados en la colección '{collection.name}'.")


if __name__ == "__main__":
    ingest_pdfs()