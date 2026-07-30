#!/usr/bin/env python3
"""
chunker.py - Smart stdout chunker
Preserves code/JSON integrity. State persistence.
"""
import sys, os, json, re
import tempfile

os.environ['TMPDIR'] = '/mnt/agents/.newfolder'
tempfile.tempdir = '/mnt/agents/.newfolder'

CHUNK_SIZE = 3000
STATE_DIR = os.path.expanduser('~/.chunker_state')

def ensure_state_dir():
    os.makedirs(STATE_DIR, exist_ok=True)

def get_state_file(filepath):
    import hashlib
    h = hashlib.sha256(filepath.encode()).hexdigest()[:16]
    return os.path.join(STATE_DIR, f"{h}.state")

def smart_chunk(text, chunk_size=CHUNK_SIZE):
    chunks = []
    i = 0
    while i < len(text):
        end = min(i + chunk_size, len(text))
        if end < len(text):
            last_nl = text.rfind('\n', i, end)
            if last_nl > i + chunk_size // 2:
                end = last_nl + 1
            else:
                for delim in ['}', ']', ')', ';', ',']:
                    pos = text.rfind(delim, i, end)
                    if pos > i + chunk_size // 2:
                        end = pos + 1
                        break
        chunks.append(text[i:end])
        i = end
    return chunks

def chunk_file(filepath, chunk_size=CHUNK_SIZE):
    ensure_state_dir()
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()
    chunks = smart_chunk(text, chunk_size)
    state_file = get_state_file(filepath)
    state = {'filepath': filepath, 'total_chunks': len(chunks), 'current_chunk': 0, 'chunk_size': chunk_size}
    with open(state_file, 'w') as f:
        json.dump(state, f)
    if chunks:
        print(chunks[0], end='')
        if len(chunks) > 1:
            print(f"\n\n[chunker] Chunk 1/{len(chunks)}. Run again for next chunk.")
        else:
            print(f"\n\n[chunker] Complete!")
    return len(chunks)

def next_chunk(filepath):
    state_file = get_state_file(filepath)
    if not os.path.exists(state_file):
        print(f"[chunker] No state. Run: python3 chunker.py {filepath}")
        return
    with open(state_file, 'r') as f:
        state = json.load(f)
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()
    chunks = smart_chunk(text, state['chunk_size'])
    current = state['current_chunk']
    if current >= len(chunks):
        print(f"[chunker] All chunks displayed. Resetting.")
        os.remove(state_file)
        return
    print(chunks[current], end='')
    state['current_chunk'] = current + 1
    with open(state_file, 'w') as f:
        json.dump(state, f)
    if state['current_chunk'] < len(chunks):
        print(f"\n\n[chunker] Chunk {state['current_chunk']}/{len(chunks)}. Run again.")
    else:
        print(f"\n\n[chunker] Complete!")
        os.remove(state_file)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python3 chunker.py <file>")
        sys.exit(1)
    filepath = sys.argv[1]
    state_file = get_state_file(filepath)
    if os.path.exists(state_file):
        next_chunk(filepath)
    else:
        chunk_file(filepath)
