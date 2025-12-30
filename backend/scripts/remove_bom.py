import os

def remove_bom(file_path):
    """
    Removes the BOM from a file.
    """
    BOM = b'\\xef\\xbb\\xbf'
    with open(file_path, 'rb') as f:
        content = f.read()
    if content.startswith(BOM):
        content = content[len(BOM):]
        with open(file_path, 'wb') as f:
            f.write(content)
        print(f"BOM removed from {file_path}")
    else:
        print(f"No BOM found in {file_path}")

if __name__ == "__main__":
    env_file = os.path.join(os.path.dirname(__file__), '..', '.env')
    if os.path.exists(env_file):
        remove_bom(env_file)
    else:
        print(f".env file not found at {env_file}") 