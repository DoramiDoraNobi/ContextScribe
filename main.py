import os
import json
from core.extractor import StyleExtractor
from core.generator import StyleGenerator
from core.style_profile import StyleProfile
from config import OPENROUTER_API_KEY

def main():
    if not OPENROUTER_API_KEY:
        print("ERROR: Please set OPENROUTER_API_KEY in .env file")
        return

    print("=== Style-Aware AI Writing Assistant PoC ===\n")

    # 1. User Style Input
    user_file_path = "my_writing.txt"
    if not os.path.exists(user_file_path):
        # Create default if not exists (though we created it via tool, good for safety)
        with open(user_file_path, "w") as f:
            f.write("Saya suka menulis dengan gaya santai namun berisi. Tidak terlalu baku, tapi sopan.")
    
    with open(user_file_path, "r", encoding="utf-8") as f:
        user_text = f.read().strip()
    
    print(f"--- 1. Reading Your Writing Sample ({user_file_path}) ---\nDisplaying first 100 chars: '{user_text[:100]}...'\n")

    # 2. Extract User Style
    print("Analyzing YOUR style profile...")
    extractor = StyleExtractor()
    try:
        user_profile = extractor.extract(user_text)
        print("\n--- 2. Extracted User Style ---")
        print(f"Summary: {user_profile.summary}")
    except Exception as e:
        print(f"Extraction failed: {e}")
        return

    # 3. Generate New Content (User Style Only)
    topic = "The importance of learning to code in the modern era"
    print(f"\n--- 3. Generating Content (Your Style) ---\nTopic: {topic}")
    
    generator = StyleGenerator()
    try:
        user_version_text = generator.generate(user_profile, topic)
        print("\n[Your Version Results]:")
        print(user_version_text)
    except Exception as e:
        print(f"Generation failed: {e}")

    # 4. Style Blending: User + Tere Liye
    print(f"\n--- 4. Style Blending: 'You' x 'Tere Liye' ---\nTopic: {topic}")
    
    # Sample B: Tere Liye-esque style
    tere_liye_sample = """
    Daun yang jatuh tak pernah membenci angin. Dia membiarkan dirinya jatuh begitu saja. 
    Tak ada yang melawan, tak ada yang perlu disesali. 
    Hidup ini memang tentang belajar melepaskan, tentang memahami bahwa beberapa hal ditakdirkan untuk pergi.
    Apakah kamu tahu rasanya? Seperti rintik hujan yang menghantam kaca jendela, mengalir perlahan, meninggalkan jejak dingin yang tak terhapuskan.
    Kita hanyalah sepotong senja yang menanti malam, berharap bintang akan menemani kesepian ini.
    """
    
    print("\n[Analysis] Analyzing 'Tere Liye' Style Sample...")
    tere_liye_profile = extractor.extract(tere_liye_sample)
    print(">> Profile B (Tere Liye): " + tere_liye_profile.summary)

    blending_instructions = "Blend the User's personal voice (Profile A) with the emotional, metaphorical delivery of Profile B (Tere Liye). Keep the user's clarity but add the poetic depth of B."
    
    print(f"\n[Generating] Blending styles...\nInstructions: {blending_instructions}")
    
    try:
        blended_text = generator.generate_blended(user_profile, tere_liye_profile, blending_instructions, topic)
        print("\n--- 5. Blended Result (You + Tere Liye) ---")
        print(blended_text)
    except Exception as e:
        print(f"Blending failed: {e}")

if __name__ == "__main__":
    main()
