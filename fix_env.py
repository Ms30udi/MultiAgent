"""Fix .env file by removing BOM"""
import os

env_path = 'arca_system/.env'
if os.path.exists(env_path):
    with open(env_path, 'rb') as f:
        content = f.read()
    
    # Remove BOM if present
    if content.startswith(b'\xef\xbb\xbf'):
        content = content[3:]
        with open(env_path, 'wb') as f:
            f.write(content)
        print("✓ Removed BOM from .env file")
    else:
        print("No BOM found")
    
    # Verify
    from dotenv import dotenv_values
    values = dotenv_values(env_path)
    if 'GOOGLE_API_KEY' in values:
        print(f"✓ GOOGLE_API_KEY found: {values['GOOGLE_API_KEY'][:20]}...")
    else:
        print("⚠ GOOGLE_API_KEY not found after fix")
        # Try to find it with BOM
        for key in values.keys():
            if 'GOOGLE_API_KEY' in key:
                print(f"Found key with BOM: {repr(key)}")
                # Rewrite the file correctly
                api_key = values[key]
                with open(env_path, 'w', encoding='utf-8') as f:
                    f.write(f'GOOGLE_API_KEY={api_key}\n')
                print("✓ Rewrote .env file without BOM")
                break
else:
    print(f"File not found: {env_path}")


