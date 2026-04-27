from app.database.session import SessionLocal
from app.kb.model import KBChunk, KBDocument

db = SessionLocal()
docs = db.query(KBDocument).all()

for d in docs:
    chunk_count = db.query(KBChunk).filter(KBChunk.document_id == d.id).count()
    print(f'Title: {d.title}')
    print(f'Status: {d.status}')
    print(f'Chunks: {chunk_count}')
    print('---')

db.close()