from parser.code_parser import parse_code
from rag.embedder import CodeRAG

# Simulate a user pasting their codebase
sample_code = """
def connect_to_db(host, port, timeout=30):
    conn = db.connect(host, port, timeout=timeout)
    if not conn:
        raise ConnectionError(f"Failed to connect to {host}:{port}")
    return conn

def find_user_by_id(user_id):
    conn = connect_to_db("localhost", 5432)
    result = conn.query(f"SELECT * FROM users WHERE id={user_id}")
    return result

def process_payment(user_id, amount):
    user = find_user_by_id(user_id)
    if user is None:
        raise ValueError("User not found")
    return payment_gateway.charge(user.card_token, amount)

def send_confirmation_email(user_id, order_id):
    user = find_user_by_id(user_id)
    email_service.send(user.email, f"Order {order_id} confirmed")
"""

# Step 1: Parse the code
parsed = parse_code(sample_code, file_hint="payment_service.py")
print(f"Parsed {len(parsed.chunks)} chunks: {[c['name'] for c in parsed.chunks]}")

# Step 2: Index into RAG
rag = CodeRAG()
rag.index_chunks(parsed.chunks, file_hint=parsed.file_hint)

# Step 3: Simulate an error message coming in from logs
error_query = "NullPointerException: user is None when processing payment, database timeout after 30s"

print(f"\n🔍 Query: {error_query}\n")
results = rag.retrieve(error_query, top_k=3)

for i, r in enumerate(results):
    print(f"#{i+1} [{r.relevance_score:.3f}] {r.chunk_type}: {r.chunk_name} ({r.file_hint})")
    print(f"     {r.content[:80]}...")
    print()